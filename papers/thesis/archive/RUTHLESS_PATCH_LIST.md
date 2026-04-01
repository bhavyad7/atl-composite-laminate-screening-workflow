# Ruthless patch list (exact rewrite instructions + required figures/tables)

Goal: turn the current manuscript into something an IEEE reviewer can’t trivially reject for internal inconsistency, missing definitions, or unsupported claims.

**Rule:** Do *not* add new claims unless you can show a figure/table or a reproducible computation supporting them.

---

## Patch 0 — Stop the bleeding (fatal correctness fixes)

### 0.1 Fix laminate ply-count / stacking-sequence notation

**Problem:** `$[0/45/-45/90/90/-45/45/0]_s$` implies 16 plies, contradicting “eight-ply”.

**Where:**
- Abstract: [thesis.tex](thesis.tex#L78-L88)
- Use-case geometry section: [thesis.tex](thesis.tex#L357-L365)
- Tsai–Wu section references same layup: [thesis.tex](thesis.tex#L436-L444)

**Decide and enforce ONE of the following (pick A or B and apply everywhere):**

**A) Truly 8 plies, no `_s`**
- Use: `$[0/45/-45/90/90/-45/45/0]$` (8 plies).
- If you need symmetry, explicitly state **“symmetric about mid-plane”** and show the actual ply list (8 plies) is symmetric (it is not symmetric unless the mid-plane is between plies 4–5 and the sequence mirrors; your sequence does mirror, so it is symmetric already without `_s`).

**B) Truly symmetric half-stack duplicated (16 plies), keep `_s`**
- Use: `$[0/45/-45/90]_s$` (8 plies total if `_s` means mirroring the 4-ply half-stack to make 8 plies).
- If you do this, then your existing 8-entry sequence must be replaced by a 4-entry half-stack.

**Exact rewrite (recommended option A):**
- Replace in Abstract sentence:
  - Current: “... eight-ply ... stacking sequence $[0/45/-45/90/90/-45/45/0]_s$ ...”
  - Replace with:
    - “... eight-ply quasi-isotropic laminate with stacking sequence $[0/45/-45/90/90/-45/45/0]$, which is symmetric about the laminate mid-plane (thus $\mathbf{B} \approx \mathbf{0}$).”

- Replace in Use Cases section:
  - Current: “The baseline stacking sequence is ... $[0/45/-45/90/90/-45/45/0]_s$,”
  - Replace with:
    - “The baseline stacking sequence is the quasi-isotropic, balanced layup $[0/45/-45/90/90/-45/45/0]$ (8 plies, symmetric about mid-plane).”

### 0.2 Fix trapezium geometry numbers

**Where:** [thesis.tex](thesis.tex#L357-L360)

**Exact rewrite:**
- Replace the geometry sentence block with this (keep the vertices unchanged):

```text
The panel geometry is defined by four vertices in the xy-plane (units in mm): P1=(0,0), P2=(660,350), P3=(660,982), and P4=(0,1332). The resulting quadrilateral has area A = 6.4812×10^5 mm^2 (shoelace formula) and a constant separation of 660 mm between the lines x=0 and x=660.
```

**Delete/replace these incorrect phrases:**
- “average width of approximately 750 mm” (remove)
- “area of about $6.1\times10^5$ mm$^2$” (replace with `6.4812×10^5`)

### 0.3 Replace the Tsai–Wu equation with a correct form

**Where:** [thesis.tex](thesis.tex#L438-L450)

**Problem:** current equation mixes linear and quadratic terms incorrectly and double-counts shear.

**Exact replacement equation block (plane stress):**
Replace your entire Tsai–Wu equation with:

```tex
The Tsai--Wu failure criterion for plane stress is written as
\begin{equation}
F = F_1\sigma_1 + F_2\sigma_2 + F_{11}\sigma_1^2 + F_{22}\sigma_2^2 + 2F_{12}\sigma_1\sigma_2 + F_{66}\tau_{12}^2 \le 1.
\end{equation}
```

**Then add coefficient definitions immediately after** (do not skip):

```tex
Here, the coefficients are computed from ply allowables as
\begin{align}
F_1 &= \frac{1}{X_t} - \frac{1}{X_c}, & F_{11} &= \frac{1}{X_t X_c},\\
F_2 &= \frac{1}{Y_t} - \frac{1}{Y_c}, & F_{22} &= \frac{1}{Y_t Y_c},\\
F_{66} &= \frac{1}{S_{12}^2}, & F_{12} &= -\frac{1}{2}\sqrt{F_{11}F_{22}}\quad\text{(common choice)}.
\end{align}
```

**Hard requirement:** if you show Table~`tsai_wu`, you must also state whether stresses are *global* or *local ply* stresses, and how you computed $(\sigma_1,\sigma_2,\tau_{12})$ (strain transform + ply constitutive + thickness integration). Right now it’s magic.

### 0.4 Fix the “mass reduction” claim so it’s physically meaningful

**Where:** Abstract claim [thesis.tex](thesis.tex#L84-L88), objective definition [thesis.tex](thesis.tex#L204-L214), and any “full coverage” language.

**You must choose one objective definition and make it consistent:**

**Option A (recommended for current paper):** *Replace “mass reduction” with “material usage / tape length / coverage efficiency”*
- Define `f_mass` as **total tape length × tape width × ply thickness × density**, minus baseline.
- This only makes sense if you allow partial coverage or cutouts or ply drops. If you enforce “full coverage”, this objective becomes near-constant and should be removed.

**Option B:** *Keep full coverage + fixed thickness → remove mass objective entirely*
- Replace “10–15% mass reduction” with something defensible, e.g. “objective reduction via manufacturability and stiffness trade-offs”.

**Exact rewrite for Abstract (Option B):**
- Replace:
  - “The optimized trapezium laminates achieve 10–15% mass reduction with less than 5% stiffness degradation…”
- With:
  - “The optimized designs improve the composite performance–manufacturability objective while limiting stiffness degradation to <5% relative to a baseline quasi-isotropic layup, under the specified ATL constraints.”

---

## Patch 1 — Make the problem definition reproducible

### 1.1 Replace the current generic objective with explicit, measurable terms

**Where:** [thesis.tex](thesis.tex#L204-L214)

**Replace the objective section with concrete definitions:**

```tex
Each candidate design \(x\) defines a laminate layup and a set of tape centerlines. We minimize a scalarized objective
\begin{equation}
\Objective(x) = w_m f_m(x) + w_s f_s(x) + w_p f_p(x) + w_r f_r(x),
\end{equation}
where:
(i) \(f_m\) measures material usage (or is removed if full coverage and fixed thickness are enforced);
(ii) \(f_s\) measures stiffness loss relative to the baseline using CLT-predicted compliance (define exactly which compliance/deflection);
(iii) \(f_p\) measures manufacturability penalties (curvature, min length, overlap/gap);
(iv) \(f_r\) measures robustness (e.g., worst-case objective under \(\pm\) tolerance perturbations, or simply the standard deviation over perturbations).
All terms are normalized by baseline values to make weights interpretable.
```

**Non-negotiable:** state what you use as “stiffness” (e.g., minimize compliance under load case 1 + load case 2), with units.

### 1.2 Define the design variables (“genome”) in one paragraph + one small table

**Add a table:** “Design variables used in optimization”
- Variables: orientation choices, tape endpoints/control points, number of tapes, tape width, etc.
- Allowed ranges and discreteness.
- Whether the number of tapes is variable-length or fixed.

**Minimum acceptable definition:**
- A candidate is a list of tapes per ply: `T = {t_{k,i}}`.
- Each tape has `(ply index k, orientation θ, polyline control points, width, start/end)`.

### 1.3 Fix the feasibility claim (choose one)

- If you truly generate only feasible designs: remove all talk of “feasibility rates” and “penalty-only approaches”.
- If you allow infeasible designs: explicitly define penalty functions + report feasibility rate per generation.

---

## Patch 2 — Fix the selective FEA protocol so the math works

### 2.1 Make the FEA schedule internally consistent

**Where:** [thesis.tex](thesis.tex#L263-L266) and [thesis.tex](thesis.tex#L495-L499)

**Pick one configuration and use it everywhere:**
- Example consistent choice:
  - `G_max = 200` generations
  - Validate every `K=20` generations
  - Validate top `q=10%` of population
  - Population `P=50`
  - Then FEA calls: `(G_max/K) * ceil(q*P) = (200/20)*5 = 50 calls`

**Exact rewrite suggestion:**
Replace the protocol sentence with:

```text
Every K generations, the top q% of the population (ranked by CLT objective) is re-evaluated in MAPDL. In the reported experiments we use P=50, G_max=200, K=20, q=10%, resulting in 50 MAPDL validations per run.
```

Then fix the CPU-hour paragraph so it matches those numbers.

### 2.2 Provide one validation plot

**Required figure:** CLT vs FEA scatter for the validated designs.
- x-axis: CLT prediction
- y-axis: FEA result
- Show `R²`, MAE, and N.

---

## Patch 3 — Make Results acceptable (minimum plots/tables)

Right now Results reads like numbers were invented because nothing is shown.

### 3.1 Required figures (minimum set)

1. **Convergence curves (one plot):** best-so-far objective vs iteration/generation
   - One line per algorithm (GA, PSO, SA, greedy, hybrid)
   - Report median over seeds + shaded IQR (or mean±std)

2. **Final objective distribution (boxplot or violin):** per algorithm across seeds

3. **Pareto front plot (if you claim Pareto):** mass/material usage vs stiffness loss
   - If you can’t produce this, delete “Pareto front analysis” and “Pareto archiving” claims.

4. **Manufacturability metrics plot:** distribution of curvature maxima and min tape lengths for final designs

5. **One layout figure:** show baseline vs one optimized tape layout on the trapezium
   - Must be an actual exported figure, not the placeholder box.

### 3.2 Required tables (minimum set)

1. **Experimental setup table:** P, generations/iterations, mutation schedule, PSO parameters, SA cooling, number of seeds, stopping rule.

2. **Summary metrics table:** per algorithm
   - median final objective
   - stiffness loss (%)
   - manufacturability violations (counts or rate)
   - runtime (wall clock)
   - number of FEA validations

3. **Validation table:** N validated points, R², MAE, max error.

### 3.3 Delete or rewrite any “significance testing” claim

**Where:** [thesis.tex](thesis.tex#L352-L356)

If you did not run a statistical test, delete the phrase. If you did, state exactly which test (e.g., Kruskal–Wallis + posthoc) and include p-values.

---

## Patch 4 — Fix the sensitivity section

### 4.1 Correct the caption + text to match what was varied

**Where:** [thesis.tex](thesis.tex#L473-L489)

**Exact rewrite:**
- Replace “variations in strengths and thickness” with “variations in elastic moduli and thickness”.
- If you want strength sensitivity, add a separate table and keep it out of “effective stiffness”.

### 4.2 Fix the Tsai–Wu interpretation sentence

**Where:** [thesis.tex](thesis.tex#L470-L472)

**Exact rewrite options:**
- If the load is truly `σx=100 MPa` in-plane, change the conclusion to:
  - “The results indicate the 90° plies are critical under the chosen in-plane loading due to high transverse stress in those plies.”
- Or change the load case to a truly transverse-dominated scenario and say so explicitly.

---

## Patch 5 — Bibliography corrections (must fix formatting/accuracy)

### 5.1 Fix broken Gmsh author name

**Where:** [references.bib](references.bib#L155-L161)

**Exact edit:** join the split name so it is one line:
- `Jean-Fran
  ois` → `Jean-François`

If you can’t type the accent reliably, use BibTeX escaping:
- `Jean-Fran{\c{c}}ois` is NOT correct for ç; for “çois” you need `Jean-Fran{\c{c}}ois` only for “François” actually uses “ç”. Correct is `Fran{\c{c}}ois`.

### 5.2 Fix misspelled author surname in `vandermeer2019continuous`

**Where:** [references.bib](references.bib#L214-L217)

**Exact edit:**
- Change `author={Vandermer, James D ...}` to `author={Vandermeer, James D ...}` (verify against the actual paper).

### 5.3 Cite the tools you claim to use (or delete claims)

If the pipeline claims Rhino/Grasshopper and Ridder database usage, add citations in the relevant sections:
- Parametric Modeling section: cite `rhinoceros2023` and `grasshopper2023`
- Material system section: cite `ridderdb2023`

If you won’t cite them, remove mention of them.

### 5.4 Remove conceptual citation misuse

- Do not cite `gmsh2023` in the Abstract as if it validates the “industrial digital thread”. Cite it only for meshing.

---

## Patch 6 — Style and positioning (only after the above is fixed)

1. Replace “this thesis” with “this paper” consistently (or switch the whole template away from IEEEtran).
2. Remove hype sentences (“paradigm shift”, “future of structural optimization”) unless you rewrite them into modest, evidence-based claims.
3. Reduce reliance on `sloppypar` by tightening sentences.

---

## Deliverables checklist (what must exist before you call it ‘done’)

- A manuscript with no internal contradictions on ply count, geometry, or algorithms.
- A Results section with **at least**: convergence plot, final distribution plot, manufacturability metrics, one layout figure, and a CLT-vs-FEA validation plot.
- A bibliography that compiles cleanly (no broken author fields) and contains no obvious spelling errors.

---

## Optional: strict reviewer simulation

Before submission, run this mental test: *“Can a hostile reviewer reproduce one figure from this paper using only the descriptions and citations?”*
- If not, you’re still in ‘project report’ territory, not IEEE paper territory.
