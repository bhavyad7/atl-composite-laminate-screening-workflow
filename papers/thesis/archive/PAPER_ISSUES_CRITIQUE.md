# Paper issues (sharp critique)

This file lists all issues identified in the current manuscript and bibliography. Treat the **Major Scientific/Correctness Failures** as *must-fix* before you iterate on style.

## Major Scientific/Correctness Failures (must fix or paper is not defensible)

1. **Ply count / stacking-sequence notation is wrong (fatal credibility error).**
   - You describe an **8-ply** laminate but write the stacking sequence as `$[0/45/-45/90/90/-45/45/0]_s$`, which implies **symmetry duplication** (i.e., 16 plies).
   - Locations:
     - Abstract: [thesis.tex](thesis.tex#L78-L88)
     - Geometry/materials section: [thesis.tex](thesis.tex#L357-L365)

2. **Trapezium geometry numbers are inconsistent/wrong.**
   - Using the stated vertices `(0,0)`, `(660,350)`, `(660,982)`, `(0,1332)`, the polygon area is **648120 mm²**, not `6.1×10^5 mm²`.
   - “Average width ≈ 750 mm” is also incorrect if you mean the distance between the parallel sides (it is 660 mm here).
   - Location: [thesis.tex](thesis.tex#L357-L360)

3. **Tsai–Wu failure equation is incorrect (dimensionally inconsistent + shear double-counting).**
   - As written, it is not the Tsai–Wu criterion and should not be presented as such.
   - Location: [thesis.tex](thesis.tex#L438-L450)

4. **Mass-reduction claim is incompatible with your stated constraints unless you explicitly allow variable thickness/coverage/ply drops.**
   - With fixed ply count, fixed ply thickness, fixed density, and “full coverage”, mass is essentially fixed.
   - Your objective includes a “mass reduction” term without clearly defining what mass is allowed to change.
   - Locations:
     - Objective definition: [thesis.tex](thesis.tex#L204-L214)
     - Geometry and baseline laminate definition: [thesis.tex](thesis.tex#L357-L365)

## Methodology is mostly hand-waving (reviewers will ask: where is the algorithm?)

1. **Tape-level optimization is claimed, but the paper never formally defines a reproducible optimization problem.**
   - No rigorous definition of the genome/decision variables, constraint functions, feasibility handling, or evaluation pipeline.
   - The “Problem Definition” is generic and not implementable from the description.
   - Location: [thesis.tex](thesis.tex#L204-L214)

2. **Contradictory feasibility framing (“manufacturable by construction” vs penalties/repair + feasibility rates).**
   - Either every candidate is feasible (true-by-construction), or you allow infeasible candidates and need penalties/repair and must report feasibility properly.

3. **Selective FEA protocol math does not add up / internal inconsistencies.**
   - “Every 50 generations, top 5% of population”: with population 40–60, that is ~2–3 FEA runs per check. Over 500 generations, that is ~20–30 calls, not “~125 FEA calls”.
   - Paper also mixes 200-generation and 500-generation claims.
   - Locations:
     - Protocol description: [thesis.tex](thesis.tex#L263-L266)
     - CPU-hour estimate using “~125 FEA calls”: [thesis.tex](thesis.tex#L495-L499)

4. **Unsubstantiated surrogate accuracy claims (R² values reported without evidence).**
   - You state `R^2 > 0.92` and later `R^2 = 0.94` and compare to “pure-FEA optimization R² = 0.97” with **no plot**, **no sample size**, **no split protocol**, **no error definition**.
   - Locations:
     - First claim: [thesis.tex](thesis.tex#L245-L266)
     - Second claim: [thesis.tex](thesis.tex#L495-L499)

## Results section is not publication-grade

1. **Precise-sounding statistics with no supporting figures/tables.**
   - Medians, plateau generations, feasibility %, CV %, runtime claims are presented without distributions, confidence intervals, or even a single convergence plot.

2. **“Pareto front analysis” is asserted without a Pareto plot or fully defined objectives/units.**
   - Weighted-sum + “Pareto archiving” is stated, but the paper does not show an archive, a non-dominance definition, or how constraints are treated.

3. **You claim “statistical protocols ensuring repeatability and significance testing” and show none.**
   - Location: [thesis.tex](thesis.tex#L352-L356)

## Specific technical errors beyond the big ones

1. **Sensitivity table wording is conceptually wrong.**
   - Caption says “variations in strengths and thickness”, but the table varies elastic moduli (`E1`, `E2`, `G12`) and thickness.
   - Location: [thesis.tex](thesis.tex#L473-L489)

2. **Interpretation mismatch for the Tsai–Wu example.**
   - You say 90° plies are critical under “transverse loading,” but the described case is `σx = 100 MPa` in-plane.
   - Location: [thesis.tex](thesis.tex#L436-L472)

3. **Missing/placeholder figure logic in an IEEE paper is unacceptable for submission.**
   - The manuscript will compile even if a key figure is missing, but submitting with “Missing figure” placeholder text is not acceptable.
   - Location: [thesis.tex](thesis.tex#L372-L384)

## Writing / positioning problems

1. **Genre inconsistency:** IEEE conference paper template but the text repeatedly says “this thesis.”
   - Pick one (paper vs thesis) and make the language consistent.

2. **Tone is proposal/marketing-like, not a tight scientific manuscript.**
   - Phrases like “paradigm shift” and “future of structural optimization” read as unsupported hype.

3. **Overuse of `sloppypar` is a smell.**
   - It papers over typesetting problems rather than fixing writing/structure.

## Reference accuracy audit (what’s right, what’s wrong)

### What’s OK
- Citation-key consistency is fine: **28 cited keys**, **31 BibTeX entries**, **0 missing cited entries**.

### What’s wrong (BibTeX correctness/accuracy)

1. **Broken author name formatting in `gmsh2023` due to a newline inside the author field.**
   - The author name is split as `Jean-Fran` + newline + `ois`, which can corrupt formatting.
   - Location: [references.bib](references.bib#L155-L161)

2. **Likely misspelled author surname in `vandermeer2019continuous`.**
   - BibTeX has `Vandermer` vs the key/name `vandermeer...`.
   - Location: [references.bib](references.bib#L214-L217)

3. **Unused (uncited) BibTeX entries that should be cited if you claim those tools/data are part of the pipeline.**
   - `grasshopper2023`, `rhinoceros2023`, `ridderdb2023`

4. **Conceptual misuse of citations.**
   - You cite `gmsh2023` in the Abstract in a way that suggests it supports the full “industrial digital thread” pipeline. It does not; it only supports the mesh tool.

---

## Optional next step (recommended)

Create a “patch list” with:
- exact text replacements for Abstract + Problem Definition,
- a corrected Tsai–Wu statement (with correct coefficients/units),
- corrected geometry numbers,
- and a minimal set of required plots/tables (convergence curves, distributions across seeds, Pareto front, CLT-vs-FEA scatter).
