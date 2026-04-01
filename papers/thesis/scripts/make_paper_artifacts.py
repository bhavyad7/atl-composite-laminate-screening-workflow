from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class RunMeta:
    algorithm: str
    seed: int | None
    population: int | None
    g_max: int | None
    k_validate: int | None
    q_validate: float | None
    wall_time_s: float | None


@dataclass(frozen=True)
class RunData:
    path: Path
    meta: RunMeta
    history: dict[str, list[float]]
    final: dict[str, Any]
    validation: dict[str, list[float]] | None


def _as_number(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(value)
    except Exception:
        return None


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_runs(raw_dir: Path) -> list[RunData]:
    runs: list[RunData] = []
    for path in sorted(raw_dir.glob("*.json")):
        payload = _read_json(path)
        meta = payload.get("meta", {})
        history = payload.get("history", {})
        final = payload.get("final", {})
        validation = payload.get("validation")

        runs.append(
            RunData(
                path=path,
                meta=RunMeta(
                    algorithm=str(meta.get("algorithm", "UNKNOWN")),
                    seed=meta.get("seed"),
                    population=meta.get("population"),
                    g_max=meta.get("g_max"),
                    k_validate=meta.get("k_validate"),
                    q_validate=_as_number(meta.get("q_validate")),
                    wall_time_s=_as_number(meta.get("wall_time_s")),
                ),
                history={k: list(v) for k, v in history.items() if isinstance(v, list)},
                final=final if isinstance(final, dict) else {},
                validation=validation if isinstance(validation, dict) else None,
            )
        )

    return runs


def ensure_dirs(out_root: Path) -> tuple[Path, Path]:
    charts = out_root / "Charts"
    results = out_root / "results"
    charts.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    return charts, results


def write_trapezium_geometry_figure(figs_dir: Path) -> Path:
    out = figs_dir / "fig_trapezium_geometry.pdf"

    # Vertices from the paper (mm)
    pts = np.array([[0, 0], [660, 350], [660, 982], [0, 1332], [0, 0]], dtype=float)

    fig, ax = plt.subplots(figsize=(5.0, 4.0))
    ax.plot(pts[:, 0], pts[:, 1], "k-", lw=2)
    ax.scatter(pts[:-1, 0], pts[:-1, 1], c="k", s=25)

    labels = ["P1", "P2", "P3", "P4"]
    for (x, y), label in zip(pts[:-1], labels, strict=True):
        ax.text(x + 10, y + 10, label, fontsize=10)

    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x (mm)")
    ax.set_ylabel("y (mm)")
    ax.set_title("Trapezium test panel geometry")
    ax.grid(True, alpha=0.25)

    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def _quantiles(arr: np.ndarray, qs: Iterable[float]) -> list[float]:
    if arr.size == 0:
        return [math.nan for _ in qs]
    return [float(np.nanquantile(arr, q)) for q in qs]


def export_convergence(runs: list[RunData], results_dir: Path) -> pd.DataFrame:
    records: list[dict[str, Any]] = []

    by_algo: dict[str, list[RunData]] = {}
    for run in runs:
        by_algo.setdefault(run.meta.algorithm, []).append(run)

    for algo, algo_runs in by_algo.items():
        series: list[np.ndarray] = []
        for run in algo_runs:
            it = run.history.get("iteration")
            best = run.history.get("best_objective")
            if not it or not best:
                continue
            series.append(np.asarray(best, dtype=float))

        if not series:
            continue

        max_len = max(len(s) for s in series)
        padded = np.full((len(series), max_len), np.nan, dtype=float)
        for i, s in enumerate(series):
            padded[i, : len(s)] = s

        for iteration in range(max_len):
            col = padded[:, iteration]
            q25, q50, q75 = _quantiles(col, [0.25, 0.50, 0.75])
            records.append(
                {
                    "algorithm": algo,
                    "iteration": iteration,
                    "best_objective_q25": q25,
                    "best_objective_median": q50,
                    "best_objective_q75": q75,
                }
            )

    df = pd.DataFrame.from_records(records)
    out = results_dir / "convergence_summary.csv"
    df.to_csv(out, index=False)
    return df


def export_feasibility(runs: list[RunData], results_dir: Path) -> pd.DataFrame:
    records: list[dict[str, Any]] = []

    by_algo: dict[str, list[RunData]] = {}
    for run in runs:
        by_algo.setdefault(run.meta.algorithm, []).append(run)

    for algo, algo_runs in by_algo.items():
        series: list[np.ndarray] = []
        for run in algo_runs:
            fr = run.history.get("feasible_rate")
            if not fr:
                continue
            series.append(np.asarray(fr, dtype=float))

        if not series:
            continue

        max_len = max(len(s) for s in series)
        padded = np.full((len(series), max_len), np.nan, dtype=float)
        for i, s in enumerate(series):
            padded[i, : len(s)] = s

        for iteration in range(max_len):
            col = padded[:, iteration]
            q25, q50, q75 = _quantiles(col, [0.25, 0.50, 0.75])
            records.append(
                {
                    "algorithm": algo,
                    "iteration": iteration,
                    "feasible_rate_q25": q25,
                    "feasible_rate_median": q50,
                    "feasible_rate_q75": q75,
                }
            )

    df = pd.DataFrame.from_records(records)
    out = results_dir / "feasibility_summary.csv"
    df.to_csv(out, index=False)
    return df


def plot_feasibility(feas: pd.DataFrame, figs_dir: Path) -> Path | None:
    if feas.empty:
        return None

    out = figs_dir / "fig_feasibility_rate.pdf"
    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    for algo, g in feas.groupby("algorithm"):
        x = g["iteration"].to_numpy()
        y = g["feasible_rate_median"].to_numpy()
        y1 = g["feasible_rate_q25"].to_numpy()
        y2 = g["feasible_rate_q75"].to_numpy()
        ax.plot(x, y, label=str(algo), lw=2)
        ax.fill_between(x, y1, y2, alpha=0.2)
    ax.set_xlabel("Iteration / generation")
    ax.set_ylabel("Feasible fraction")
    ax.set_ylim(0.0, 1.0)
    ax.set_title("Feasibility rate (median with IQR band)")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_convergence(convergence: pd.DataFrame, figs_dir: Path) -> Path | None:
    if convergence.empty:
        return None

    out = figs_dir / "fig_convergence.pdf"

    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    for algo, g in convergence.groupby("algorithm"):
        x = g["iteration"].to_numpy()
        y = g["best_objective_median"].to_numpy()
        y1 = g["best_objective_q25"].to_numpy()
        y2 = g["best_objective_q75"].to_numpy()
        ax.plot(x, y, label=str(algo), lw=2)
        ax.fill_between(x, y1, y2, alpha=0.2)

    ax.set_xlabel("Iteration / generation")
    ax.set_ylabel("Best-so-far objective")
    ax.set_title("Convergence (median with IQR band)")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def export_final_metrics(runs: list[RunData], results_dir: Path) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for run in runs:
        manuf = run.final.get("manufacturability", {}) if isinstance(run.final, dict) else {}
        rows.append(
            {
                "algorithm": run.meta.algorithm,
                "seed": run.meta.seed,
                "best_objective": _as_number(run.final.get("best_objective"))
                if isinstance(run.final, dict)
                else None,
                "stiffness_loss_pct": _as_number(run.final.get("stiffness_loss_pct"))
                if isinstance(run.final, dict)
                else None,
                "max_curvature_mm_inv": _as_number(manuf.get("max_curvature_mm_inv")),
                "min_tape_length_mm": _as_number(manuf.get("min_tape_length_mm")),
                "overlap_frac": _as_number(manuf.get("overlap_frac")),
                "gap_frac": _as_number(manuf.get("gap_frac")),
                "coverage_frac": _as_number(manuf.get("coverage_frac")),
                "wall_time_s": run.meta.wall_time_s,
            }
        )

    df = pd.DataFrame(rows)
    df.to_csv(results_dir / "final_metrics.csv", index=False)
    return df


def plot_final_objective_boxplot(final_metrics: pd.DataFrame, figs_dir: Path) -> Path | None:
    if final_metrics.empty or "best_objective" not in final_metrics:
        return None

    df = final_metrics.dropna(subset=["best_objective"])
    if df.empty:
        return None

    out = figs_dir / "fig_final_objective_boxplot.pdf"

    algos = list(df["algorithm"].unique())
    data = [df.loc[df["algorithm"] == a, "best_objective"].to_numpy() for a in algos]

    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    ax.boxplot(data, labels=algos, showmeans=True)
    ax.set_ylabel("Final best objective")
    ax.set_title("Final objective distribution across seeds")
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_manufacturability_metrics(final_metrics: pd.DataFrame, figs_dir: Path) -> Path | None:
    if final_metrics.empty:
        return None

    required = ["max_curvature_mm_inv", "min_tape_length_mm"]
    df = final_metrics.dropna(subset=[c for c in required if c in final_metrics.columns], how="any")
    if df.empty or not all(c in df.columns for c in required):
        return None

    out = figs_dir / "fig_manufacturability_metrics.pdf"
    algos = list(df["algorithm"].unique())

    curv = [df.loc[df["algorithm"] == a, "max_curvature_mm_inv"].to_numpy() for a in algos]
    length = [df.loc[df["algorithm"] == a, "min_tape_length_mm"].to_numpy() for a in algos]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 3.4))
    ax1.boxplot(curv, labels=algos, showmeans=True)
    ax1.set_title("Max curvature")
    ax1.set_ylabel(r"$\\kappa_{\\max}$ (mm$^{-1}$)")
    ax1.grid(True, axis="y", alpha=0.25)

    ax2.boxplot(length, labels=algos, showmeans=True)
    ax2.set_title("Min tape length")
    ax2.set_ylabel("$L_{t,\\min}$ (mm)")
    ax2.grid(True, axis="y", alpha=0.25)

    fig.suptitle("Manufacturability metrics across seeds")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_tradeoff(final_metrics: pd.DataFrame, figs_dir: Path) -> Path | None:
    # Minimal trade-off visualization using available scalar metrics.
    if final_metrics.empty:
        return None
    if "stiffness_loss_pct" not in final_metrics.columns or "max_curvature_mm_inv" not in final_metrics.columns:
        return None

    df = final_metrics.dropna(subset=["stiffness_loss_pct", "max_curvature_mm_inv"])
    if df.empty:
        return None

    out = figs_dir / "fig_pareto_tradeoff.pdf"
    fig, ax = plt.subplots(figsize=(4.8, 3.8))
    for algo, g in df.groupby("algorithm"):
        ax.scatter(g["stiffness_loss_pct"], g["max_curvature_mm_inv"], s=25, alpha=0.75, label=str(algo))
    ax.set_xlabel("Stiffness loss (%)")
    ax.set_ylabel(r"Max curvature $\\kappa_{\\max}$ (mm$^{-1}$)")
    ax.set_title("Stiffness vs manufacturability trade-off")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def export_summary_table(final_metrics: pd.DataFrame, results_dir: Path) -> Path | None:
    if final_metrics.empty:
        return None

    grouped = final_metrics.groupby("algorithm", dropna=False)

    def _iqr(series: pd.Series) -> float:
        series = series.dropna()
        if series.empty:
            return float("nan")
        return float(series.quantile(0.75) - series.quantile(0.25))

    summary = pd.DataFrame(
        {
            "Final objective (median)": grouped["best_objective"].median(),
            "Final objective (IQR)": grouped["best_objective"].apply(_iqr),
            "Stiffness loss % (median)": grouped["stiffness_loss_pct"].median(),
            "Max curvature (median)": grouped["max_curvature_mm_inv"].median(),
            "Min tape length mm (median)": grouped["min_tape_length_mm"].median(),
            "Wall time s (median)": grouped["wall_time_s"].median(),
        }
    ).reset_index()

    out_csv = results_dir / "summary_metrics.csv"
    summary.to_csv(out_csv, index=False)
    return out_csv


def export_experimental_setup_table(runs: list[RunData], results_dir: Path) -> Path:
    # Conservative: show the most common settings per algorithm.
    rows: list[dict[str, Any]] = []
    for run in runs:
        rows.append(
            {
                "Algorithm": run.meta.algorithm,
                "Seed": run.meta.seed,
                "P": run.meta.population,
                "G_max": run.meta.g_max,
                "K": run.meta.k_validate,
                "q": run.meta.q_validate,
            }
        )

    df = pd.DataFrame(rows)
    out_csv = results_dir / "experimental_setup.csv"
    df.to_csv(out_csv, index=False)

    return out_csv


def export_validation(runs: list[RunData], results_dir: Path, figs_dir: Path) -> tuple[Path | None, Path | None]:
    records: list[dict[str, Any]] = []
    all_x: list[float] = []
    all_y: list[float] = []

    for run in runs:
        if not run.validation:
            continue
        x = run.validation.get("clt_pred")
        y = run.validation.get("fea_value")
        if not isinstance(x, list) or not isinstance(y, list) or len(x) != len(y) or len(x) == 0:
            continue
        x_arr = np.asarray(x, dtype=float)
        y_arr = np.asarray(y, dtype=float)

        all_x.extend(x_arr.tolist())
        all_y.extend(y_arr.tolist())

        err = y_arr - x_arr
        mae = float(np.nanmean(np.abs(err)))
        max_err = float(np.nanmax(np.abs(err)))

        # R^2 (with nan-safe handling)
        y_mean = float(np.nanmean(y_arr))
        ss_res = float(np.nansum((y_arr - x_arr) ** 2))
        ss_tot = float(np.nansum((y_arr - y_mean) ** 2))
        r2 = float("nan") if ss_tot == 0 else 1.0 - ss_res / ss_tot

        records.append(
            {
                "algorithm": run.meta.algorithm,
                "seed": run.meta.seed,
                "n": int(len(x_arr)),
                "mae": mae,
                "max_abs_error": max_err,
                "r2": r2,
            }
        )

    df = pd.DataFrame.from_records(records)
    if not df.empty:
        df.to_csv(results_dir / "validation_metrics.csv", index=False)
    else:
        pass

    if all_x and all_y:
        out_fig = figs_dir / "fig_clt_vs_fea.pdf"
        x_arr = np.asarray(all_x, dtype=float)
        y_arr = np.asarray(all_y, dtype=float)
        fig, ax = plt.subplots(figsize=(4.5, 3.8))
        ax.scatter(x_arr, y_arr, s=18, alpha=0.7)
        lims = [float(np.nanmin([x_arr.min(), y_arr.min()])), float(np.nanmax([x_arr.max(), y_arr.max()]))]
        ax.plot(lims, lims, "k--", lw=1)
        ax.set_xlabel("CLT prediction")
        ax.set_ylabel("FEA value")
        ax.set_title("CLT vs MAPDL validation")
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        fig.savefig(out_fig)
        plt.close(fig)
    else:
        out_fig = None

    return None, out_fig


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate paper figures/tables from raw run logs")
    parser.add_argument("--raw", type=str, required=True, help="Path to thesis/results/raw")
    parser.add_argument(
        "--out",
        type=str,
        required=True,
        help="Path to thesis folder (writes Charts/ figures + results/ CSVs)",
    )
    parser.add_argument(
        "--include-benchmarking",
        action="store_true",
        help="Also generate convergence/boxplot benchmarking figures (disabled by default)",
    )
    args = parser.parse_args()

    raw_dir = Path(args.raw)
    out_root = Path(args.out)

    figs_dir, results_dir = ensure_dirs(out_root)

    # Always generate geometry figure (independent of optimization runs)
    write_trapezium_geometry_figure(figs_dir)

    runs = load_runs(raw_dir)
    if not runs:
        print(f"No run JSON files found in: {raw_dir}")
        print("Generated only the trapezium geometry figure.")
        return 0

    export_experimental_setup_table(runs, results_dir)

    if args.include_benchmarking:
        conv = export_convergence(runs, results_dir)
        plot_convergence(conv, figs_dir)

    feas = export_feasibility(runs, results_dir)
    plot_feasibility(feas, figs_dir)

    final_metrics = export_final_metrics(runs, results_dir)

    if args.include_benchmarking:
        plot_final_objective_boxplot(final_metrics, figs_dir)

    plot_manufacturability_metrics(final_metrics, figs_dir)
    plot_tradeoff(final_metrics, figs_dir)
    export_summary_table(final_metrics, results_dir)

    export_validation(runs, results_dir, figs_dir)

    print("Done. Wrote Charts/ figures and results/ CSVs under:")
    print(out_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
