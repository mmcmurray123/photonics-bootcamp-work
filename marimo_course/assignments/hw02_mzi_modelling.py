#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "marimo>=0.17.0",
#   "pyzmq",
# ]
# ///

import marimo

__generated_with = "0.19.4"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    import marimo as mo
    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # HW02 — MZI modelling (FSR and ΔL)

    Companion lab notebook: `marimo_course/lessons/w02_mzi_modelling.py`

    Default band: **TE @ 1550 nm** (1310 nm is optional extension).

    **What to submit (minimal)**
    1. Your implemented `fsr_estimate_nm(...)` function.
    2. A chosen ΔL (µm) and predicted FSR (nm) near 1550 nm.
    3. A screenshot or saved image of an MZI spectrum (from the lab notebook) showing multiple fringes.
    4. A short paragraph explaining your ΔL choice (trade-offs and constraints).
    """)
    return


@app.function
def fsr_estimate_nm(*, wl0_nm: float, ng: float, delta_L_um: float) -> float | None:
    """
    Estimate the MZI free spectral range (FSR) in nm.

    Rule-of-thumb near wl0:
      FSR ≈ wl0^2 / (ng * ΔL)

    Unit convention for this homework:
      - wl0_nm: nm
      - delta_L_um: µm
      - return value: nm

    TODO (student): implement the formula and unit conversion.
    """
    if wl0_nm <= 0 or ng <= 0 or delta_L_um <= 0:
        return None

    return wl0_nm**2/(ng*delta_L_um*1e3)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## Task 1 — Implement `fsr_estimate_nm`

    Implement `fsr_estimate_nm` above, then run the simple checks below (next cell).

    **Expected order-of-magnitude**
    - With ΔL = 10 µm and ng ≈ 4.2 at 1550 nm, FSR should be on the order of **tens of nm** (≈ 50–60 nm).
    - Doubling ΔL should roughly halve the FSR.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    wl0_nm_check = 1550.0
    ng_check = 4.19

    delta_L_um_values = (10.0, 20.0, 50.0)
    answers = []
    for delta_L_um_i in delta_L_um_values:
        fsr_nm_i = fsr_estimate_nm(wl0_nm=wl0_nm_check, ng=ng_check,delta_L_um=delta_L_um_i)
        answers.append(
            f"- λ0={wl0_nm_check:.0f} nm, ng={ng_check:.2f}, ΔL={delta_L_um_i:.0f} µm → "
        f"FSR = `{fsr_nm_i}` nm")

    mo.md("\n".join(answers))

    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Task 2 — Choose ΔL (a design decision)

    Pick a ΔL that gives a spectrum with multiple fringes over a measurement span near **1550 nm**.

    For this homework, assume:
    - center wavelength: **1550 nm**
    - measurement span: **100 nm** (adjust to match what you used in the lab notebook if different)
    - desired fringes visible across the span: **≥ 3**

    Edit the variables in the next cell to record your choice and justification.
    """)
    return


@app.cell
def _(mo):
    # === EDIT THIS CELL ===
    wl0_nm = 1550.0
    ng = 4.19
    measurement_span_nm = 100.0

    chosen_delta_L_um = 50.0
    justification = "I want to see plenty of fringes that are not too close to one another with these parameters, in my simulation, I see about in the visualization over 5 full oscillations, and the prediction in in this cell lines up well also"

    # === DO NOT EDIT BELOW (unless you want to) ===
    predicted_fsr_nm = fsr_estimate_nm(wl0_nm=wl0_nm, ng=ng, delta_L_um=chosen_delta_L_um)
    fringes_est = (
        None
        if predicted_fsr_nm in (None, 0)
        else float(measurement_span_nm) / float(predicted_fsr_nm)
    )

    mo.md(
        "\n".join(
            [
                f"- Chosen ΔL: `{chosen_delta_L_um}` µm",
                f"- Predicted FSR: `{predicted_fsr_nm}` nm",
                f"- Estimated fringes across {measurement_span_nm:.0f} nm: `{fringes_est}`",
                "",
                f"**Justification:** {justification}",
            ]
        )
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Task 3 — Short reflection (edit this cell)

    Replace the bullets below with your answer:

    **How does your layout choice (ΔL) show up in the measured spectrum (FSR)?**

        The measured FSR is inversley proportional to the length difference.

        I explain more below, but the tldr version of my answer is that a given difference in wavelength $\Delta \lambda$ becomes more significant as $\Delta L$ increases, and the number of wavelengths for which constructive interference occurs in the interferometer increases (thus making the FSR narrower and narrower).

          A clear way to think about it for me is this: Let's say you have an interferometer. You send two wavelengths through the system, and calculate two phase differences at the output caused because of some path length difference in the system

          The larger wavelength has a smaller spatial frequency (less wavelengths fit in the path it travels), and therefore less cycles of phase are picked up as it experiences the path length difference and interferes with itself. The opposite is true for the smaller wavelength.

        So it makes sense that the differnce between the two phase differences measured at the output of the interferometer increases as the difference in wavelengths increases, and the effect of this difference is "magnified" by the path length difference, and since this phase difference can be wrapped into multiples of $2\pi$, the number of instances of constructive interference occurs across your wavelength band.

    **Name one reason a measured spectrum might deviate from the ideal analytic model.**

        One reason could be effective index $n_{\text{eff}}$ might actually vary from what we input in our simulation due to differences in the environment (like temperature) and fabrication error.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Optional extension (advanced) — 1310 nm

    Compare the predicted FSR at 1310 nm vs 1550 nm for the same ΔL.
    """)

    wl0_1550_nm = 1550.0
    wl0_1310_nm = 1310.0
    ng_ext = 4.19
    delta_L_um_ext = 25.0

    fsr_1550 = fsr_estimate_nm(wl0_nm=wl0_1550_nm, ng=ng_ext, delta_L_um=delta_L_um_ext)
    fsr_1310 = fsr_estimate_nm(wl0_nm=wl0_1310_nm, ng=ng_ext, delta_L_um=delta_L_um_ext)

    mo.md(
        f"With ΔL={delta_L_um_ext:.0f} µm and ng={ng_ext:.2f}: "
        f"FSR@1550 = `{fsr_1550}` nm, FSR@1310 = `{fsr_1310}` nm"
    )
    return


if __name__ == "__main__":
    app.run()
