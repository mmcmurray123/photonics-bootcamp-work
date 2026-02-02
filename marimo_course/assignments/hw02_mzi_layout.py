#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "marimo>=0.19.0",
#   "pyzmq",
#   "gdsfactory",
#   "matplotlib==3.10.8",
#   "numpy==2.4.1",
#   "simphony==0.7.3",
#   "sax==0.14.7",
#   "jax==0.8.2",
#   "polars==1.37.1",
#   "altair==6.0.0",
#   "helpers==0.2.0",
# ]
# ///

import marimo

__generated_with = "0.18.4"
app = marimo.App()


@app.cell(hide_code=True)
def _():

    import marimo as mo
    # <<<<<<< Updated upstream
    # =======
    import os

    return (mo,)


@app.cell
def _(mo):
    from _assignment_template import load_lesson_template, _ensure_lessons_on_path
    from io import BytesIO  # <--- Add this import
    _ensure_lessons_on_path()

    from _notebook_template import optional_import

    inject_css, make_doc_helpers, make_health_refresh_button, header = load_lesson_template()

    inject_css(mo)

    doc_badges, doc_callout_html, doc_callout_list = make_doc_helpers(mo)
    return BytesIO, doc_callout_list, header


@app.cell(hide_code=True)
def _(header, mo):
    header(
        mo,
        title="HW02 — MZI layout + openEBL prep",
        subtitle=(
            "Build a student-owned MZI layout in Python using the SiEPIC-EBeam PDK cells, "
            "then add PinRec/DevRec/labels and export a submission-ready GDS."
        ),
        badges=["Week 2", "Homework", "PDK layout", "openEBL prep"],
        toc=[
            ("Overview", "overview"),
            ("Build MZI", "build"),
            ("Add Submission Layers", "layers"),
            ("Export", "export"),
        ],
        build="2026-01-16",
    )
    return


@app.cell(hide_code=True)
def _(doc_callout_list, mo):
    overview_md = mo.md(r"""
    <a id="overview"></a>
    ## Overview

    This homework guides you through **building your own MZI layout** and preparing it
    for openEBL submission. You will:

    1. Choose PDK cells for the splitter/combiner and grating couplers.
    2. Build an MZI with a chosen ΔL.
    3. Add PinRec, DevRec, and Text labels.
    4. Export a submission-ready GDS.
    """)

    doc_callout_list(
        "info",
        tag="What to submit",
        title="Submission checklist",
        items=[
            "Your exported GDS in `openEBL-2026-02/submissions/` (named per run rules).",
            "A screenshot of the final layout (showing ports + DevRec).",
            "Both output ports are present and labeled in the final GDS.",
            "Short note: your ΔL and target FSR.",
        ],
    )
    return (overview_md,)


@app.cell(hide_code=True)
def _(overview_md):
    overview_md
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Tasks (do these in order)

    1. **Simphony (single output):** Use Simphony + SAX to plot the spectrum for the
       single output port in the starter layout.
    2. **Layout update:** Add a second output port to your layout GDS and make the
       layout submission‑ready (PinRec, DevRec, labels, Floorplan if required).
    3. **Simphony (both outputs):** Update your circuit model to expose both outputs
       and plot both spectra (through + cross).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <a id="build"></a>
    ## Build MZI (PDK cells + routing)

    **Edit the parameters below.** The starter layout exposes a single output;
    you will add a second output port later in the assignment.
    """)
    return


@app.cell
def _(mo):

    username = "mmcmurray123"
    openebl_path = "openEBL-2026-02"
    delta_length_um = 50.0
    base_length = 15.0
    length_x_um = base_length
    length_y_um = base_length
    splitter_gds = (
        "SiEPIC_EBeam_PDK/klayout/EBeam/gds/EBeam/ebeam_bdc_te1550.gds"
    )
    splitter_cell = "ebeam_bdc_te1550"

    gc_gds = "SiEPIC_EBeam_PDK/klayout/EBeam/gds/EBeam/ebeam_gc_te1550.gds"
    gc_cell = "ebeam_gc_te1550"

    export_gds = f"{openebl_path}/submissions/EBeam_{username}.gds"

    mo.md(
        f"- ΔL: `{delta_length_um}` µm\n"
        f"- length_x: `{length_x_um}` µm\n"
        f"- length_y: `{length_y_um}` µm\n"
        f"- splitter cell: `{splitter_cell}`\n"
        f"- GC cell: `{gc_cell}`\n"
        f"- export path: `{export_gds}`\n"
    )



    return (
        base_length,
        delta_length_um,
        export_gds,
        gc_cell,
        gc_gds,
        length_x_um,
        length_y_um,
        splitter_cell,
        splitter_gds,
    )


@app.cell
def _(
    BytesIO,
    delta_length_um,
    gc_cell,
    gc_gds,
    length_x_um,
    length_y_um,
    mo,
    splitter_cell,
    splitter_gds,
):
    import pathlib as pathlib_hw
    import gdsfactory as gf
    from gdsfactory.add_ports import add_ports_from_markers_center
    from gdsfactory.read import import_gds
    from gdsfactory.port import auto_rename_ports_orientation
    from gdsfactory.technology import LayerMap  
    from gdsfactory.typings import Layer



    import gdsfactory as gf  
    from gdsfactory.technology import LayerMap  
  
    class OpenEBL_Layers(LayerMap):  
        """Custom layer mapping for your PDK."""  

        # Fabricated layers  
        SI: Layer = (1, 0)  # Silicon geometries  
        # Virtual layers    
        FLOORPLAN: Layer = (99, 0)  # Layout design area  
        TEXT: Layer = (10, 0)  # Text labels  
        DEVREC: Layer = (68, 0)  # Device recognition  
        PINREC: Layer = (1, 10)  # Port/pins recognition  
        WAVEGUIDE: Layer = (1, 99)  # Waveguide guiding shape  
        SEM: Layer = (200, 0)  # SEM image requests  
  
    # Use in your PDK  
    LAYERS = OpenEBL_Layers

    OPENEBL_PDK = gf.Pdk(  
        name="openEBL",  
        layers=OpenEBL_Layers,  
    )  

    splitter_path = pathlib_hw.Path(splitter_gds)
    gc_path = pathlib_hw.Path(gc_gds)

    # clear cache
    gf.clear_cache()

    # set pdk 
    if hasattr(gf, "gpdk") and hasattr(gf.gpdk, "PDK"):
        gf.gpdk.PDK.activate()
    else:
        gf.pdk.get_generic_pdk().activate()

    # # add splitter component
    # splitter = import_gds(splitter_path, cellname=splitter_cell, rename_duplicated_cells=True)
    # add_ports_from_markers_center(splitter, pin_layer=LAYERS.PINREC, port_layer=LAYERS.SI)
    # auto_rename_ports_orientation(splitter)
    # splitter.remove_layers(layers=[LAYERS.PINREC, LAYERS.DEVREC], recursive=True)
    # splitter.name = f"{splitter_cell}_splitter"




    # # add the grating coupler 
    # gc = import_gds(gc_path, cellname=gc_cell, rename_duplicated_cells=True)
    # add_ports_from_markers_center(gc, pin_layer=LAYERS.PINREC, port_layer=LAYERS.SI)
    # auto_rename_ports_orientation(gc)
    # gc.remove_layers(layers=[LAYERS.PINREC,LAYERS.DEVREC], recursive=True)
    # gc.name = f"{gc_cell}_gc"


    # Splitter - FIXED  
    splitter = import_gds(splitter_path, cellname=splitter_cell, rename_duplicated_cells=True)  
    add_ports_from_markers_center(splitter, pin_layer=LAYERS.PINREC, port_layer=LAYERS.SI)  
    auto_rename_ports_orientation(splitter)  
    splitter.remove_layers(layers=[LAYERS.PINREC, LAYERS.DEVREC], recursive=True)  # ← CORRECTED  
    splitter.name = f"{splitter_cell}_splitter"  
  
    # Grating coupler - ALREADY CORRECT    
    gc = import_gds(gc_path, cellname=gc_cell, rename_duplicated_cells=True)  
    add_ports_from_markers_center(gc, pin_layer=LAYERS.PINREC, port_layer=LAYERS.SI)  
    auto_rename_ports_orientation(gc)  
    gc.remove_layers(layers=[LAYERS.PINREC, LAYERS.DEVREC], recursive=True)  # ← This was already correct  
    gc.name = f"{gc_cell}_gc"

    # create the mzi component
    mzi = gf.components.mzi(
        splitter=splitter,
        combiner=splitter,
        cross_section=gf.cross_section.strip(layer=LAYERS.SI, width=0.5),
        port_e1_splitter="oE1",
        port_e0_splitter="oE0",
        port_e1_combiner="oE1",
        port_e0_combiner="oE0",
        delta_length=float(delta_length_um),
        length_x=float(length_x_um),
        length_y=float(length_y_um),
    )

    # For debugging MZI ports:  
    print("MZI ports:")  
    for p in mzi.ports:  # Use 'p' instead of 'port'  
        print(f"  {p.name}: orientation={p.orientation}, type={p.port_type}")
    gc_port_name = "oE0"  
    gc_port = gc.ports[gc_port_name]  
    rotation = (180 - gc_port.orientation) % 360  
    if rotation:  
        gc_rotated = gf.functions.rotate(gc, rotation)  
    else:  
        gc_rotated = gc  
  
    def select_mzi_ports(ports):  
        """Select the 4 MZI optical ports."""  
        return [ports[name] for name in ["o1", "o2", "o3", "o4"] if name in ports]  


    mzi_ports = mzi.ports
    if hasattr(mzi.ports, "get") and all(name in mzi.ports for name in ("o1", "o2", "o3")):
        mzi_input = mzi.ports["o1"]
        mzi_out_through = mzi.ports["o2"]
        mzi_out_cross = mzi.ports["o3"]
    else:
        optical_ports = [
            p for p in mzi_ports if getattr(p, "port_type", None) in (None, "optical")
        ]
        mzi_ports = optical_ports or mzi_ports
        mzi_input = min(mzi_ports, key=lambda p: p.center[0])
        mzi_outputs = [p for p in mzi_ports if p is not mzi_input]
        mzi_outputs = sorted(mzi_outputs, key=lambda p: p.center[1])
        if len(mzi_outputs) >= 2:
            mzi_out_cross, mzi_out_through = mzi_outputs[0], mzi_outputs[-1]
        else:
            mzi_out_through = mzi_outputs[0]
            mzi_out_cross = mzi_outputs[0]


    port_names = [mzi_input.name, mzi_out_through.name, mzi_out_cross.name]  
  

    c = gf.routing.add_fiber_array(  
        component=mzi,  
        grating_coupler=gc_rotated,  
        gc_port_name=gc_port_name,  
        pitch=127.0,  
        radius=20.0,  
        with_loopback=False,  
        start_straight_length=0.0,  
        end_straight_length=0.0,  
        force_manhattan=True,  
        port_names=port_names,  # Use this instead of select_ports  
    )


    # After add_fiber_array, check what layers exist  
    from gdsfactory.functions import get_layers


    fig = c.plot()


    c.pprint_ports()
    if fig is None:
        import matplotlib.pyplot as plt
        print('here')
        fig = plt.gcf()
    buf = BytesIO()
    fig.savefig(buf,format="png", bbox_inches="tight")
    buf.seek(0)
    preview = mo.vstack(
        [
            mo.md("### Layout preview (MZI + grating couplers)"),
            mo.image(buf),
        ]
    )
    preview


    return (c,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Add second output port (layout)

    Your initial layout only exposes **one output**. Before submission, add a second
    output port to the GDS (cross port) so your layout has both through + cross outputs.

    **Checklist**
    - The second port is on PinRec (1/10).
    - Port names are distinct (e.g., `o_through`, `o_cross` or similar).
    - The port orientation is correct for the output waveguide.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <a id="layers"></a>
    ## Add submission layers

    These layers are required for openEBL checks. In this homework, we will add them for you:

    - **PinRec (1/10)** for ports
    - **DevRec (68/0)** around the device
    - **Text (10/0)** for labels
    - **Floorplan (99/0)** if required by your run
    """)
    return


@app.cell
def _(c, mo):
    mo.stop(
        c is None,
        mo.md("No layout available yet.")
    )

    import math


    pin_layer = (1, 10)
    # PinRec must be fully inside the waveguide material (Si/SiN) to pass the deck:
    # keep it smaller than the waveguide width and inset from the GC interface.
    pin_length = 0.6
    pin_inset = 0.2
    ports = c.ports
    port_list = list(ports.values()) if hasattr(ports, "values") else list(ports)
    for port in port_list:
        cx, cy = port.center
        orientation = getattr(port, "orientation", None)
        if orientation is None:
            orientation = 0.0

        theta = float(orientation) * math.pi / 180.0
        # Move the PinRec rectangle into the waveguide (opposite the port normal)
        dx = -math.cos(theta) * (pin_length / 2 + pin_inset)
        dy = -math.sin(theta) * (pin_length / 2 + pin_inset)
        px, py = cx + dx, cy + dy

        # Rectangle defined in local coords; long axis along +x, then rotate.
        phi = (float(orientation) + 180.0) * math.pi / 180.0
        cphi, sphi = math.cos(phi), math.sin(phi)

        wg_w = float(getattr(port, "width", 0.5))
        w = max(0.2, min(wg_w * 0.8, wg_w - 0.05))
        local = [
            (-pin_length / 2, -w / 2),
            (pin_length / 2, -w / 2),
            (pin_length / 2, w / 2),
            (-pin_length / 2, w / 2),
        ]
        pts = [(px + lx * cphi - ly * sphi, py + lx * sphi + ly * cphi) for lx, ly in local]
        c.add_polygon(
            pts,
            layer=pin_layer,
        )

    layout_bbox = c.bbox() if callable(getattr(c, "bbox", None)) else c.bbox
    if hasattr(layout_bbox, "left"):
        xmin, ymin, xmax, ymax = (
            layout_bbox.left,
            layout_bbox.bottom,
            layout_bbox.right,
            layout_bbox.top,
        )
    else:
        (xmin, ymin), (xmax, ymax) = layout_bbox[0], layout_bbox[1]

    pad = 20.0
    c.add_polygon(
        [
            (xmin - pad, ymin - pad),
            (xmax + pad, ymin - pad),
            (xmax + pad, ymax + pad),
            (xmin - pad, ymax + pad),
        ],
        layer=(68, 0),
    )
    c.add_polygon(
        [
            (xmin - pad, ymin - pad),
            (xmax + pad, ymin - pad),
            (xmax + pad, ymax + pad),
            (xmin - pad, ymax + pad),
        ],
        layer=(99, 0),
    )

    c.add_label(text="TOP", position=(xmin, ymax + 10.0), layer=(10, 0))
    c.add_label(text="MZI", position=(xmin, ymin - 10.0), layer=(10, 0))

    mo.md("Added PinRec/DevRec/Text/Floorplan layers to the layout.")


    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Simphony spectrum (blank cell — student work)

    Use Simphony + SAX to build an MZI circuit model and plot spectra.
    Leave your code in this cell for grading.

    **Requirements**
    1. Use SiEPIC compact models (`simphony.libraries.siepic`).
    2. Plot **one output port** that matches the starter layout (single output).
    3. After you add a second output port to your layout GDS, plot **both outputs** (through + cross).
    4. Sweep wavelength near 1550 nm (e.g., 1.53–1.57 µm).
    """)
    return


@app.cell
def _(base_length, delta_length_um, mo):
    # >>>>>>> Stashed changes
    # === STUDENT: WRITE YOUR SIMPHONY/SAX CODE HERE ===
    import numpy as np
    import sax
    import jax.numpy as jnp
    from simphony.libraries import siepic
    import polars as pl
    import altair as alt
    from _notebook_template import badge_row, download_csv_button
    import sys
    print(sys.executable)

    from pathlib import Path
    import importlib
    new_dir = '/home/matthew/photonics562/Photonics-Bootcamp'
    sys.path.insert(0, str(new_dir)) 
    import helpers
    importlib.reload(helpers)
    from helpers import fsr_estimate_nm,auto_fsr_from_curve,_local_maxima_indices

    # INPUT PARAMS
    _measurement_span_um = float(0.06)
    _wl_0_um=1.55
    _n_wavelengths = int(1000)
    _semilog = bool(False)
    _base_length_um = float(base_length) # this should match what is in gdsfactory
    _delta_length_um = float(delta_length_um) # this should match what is in gdsfactory


    # 1) Define a netlist (splitter -> two arms -> combiner).
    # To simulate we will have a splitter into a short wg and a long wg,
    # then put a 2X2 coupler on the end so that you can observe both through and cross ouptput
    nl={
        "instances": {
            "splitter": "y_branch",
            "short_wg": "waveguide",
            "long_wg": "waveguide",
            "2x2_coupler": "bidirectional_coupler",
            "gc_through": "grating_coupler",
            "gc_cross": "grating_coupler"
        },
        "connections": {
            "splitter,port_2": "short_wg,o0",
            "splitter,port_3": "long_wg,o0",
            "short_wg,o1": "2x2_coupler,port_1",
            "long_wg,o1": "2x2_coupler,port_2",
            "2x2_coupler,port_3": "gc_through,o1",
            "2x2_coupler,port_4": "gc_cross,o1"

        },
        "ports": {
            "input": "splitter,port_1",
            "through": "gc_through,o0",
            "cross": "gc_cross,o0",
        },
    }

    # 2) Build the circuit with sax.circuit

    mzi_circuit, _ = sax.circuit(
                netlist=nl,
                models={"bidirectional_coupler": siepic.bidirectional_coupler,"waveguide": siepic.waveguide, "y_branch": siepic.y_branch, "grating_coupler": siepic.grating_coupler})

    # 3) Plot the single output (through) that matches the starter layout.

    _sim_circuit = mzi_circuit
    _center_measurement_um = float(_wl_0_um)
    _wl_min_um = float(_center_measurement_um - _measurement_span_um/2)
    _wl_max_um = float(_center_measurement_um + _measurement_span_um/2)
    _log_floor = float(1e-6)
    _simphony_runtime_error = ""
    _sim_df = None
    _wl_sim = jnp.linspace(_wl_min_um, _wl_max_um, _n_wavelengths)
    _base_length_um = float(base_length)
    _delta_length_um = float(delta_length_um)
    wg_pol = "te"
    wg_width_nm = 500.0
    wg_height_nm = 220.0
    wg_loss = 0

    sim_kwargs = {
        "wl": _wl_sim,
        "short_wg": {
            "length": _base_length_um,
            "pol": wg_pol,
            "width": wg_width_nm,
            "height": wg_height_nm,
            "loss": wg_loss,
        },
        "long_wg": {
            "length": (_base_length_um + _delta_length_um),
            "pol": wg_pol,
            "width": wg_width_nm,
            "height": wg_height_nm,
            "loss": wg_loss,
        },
        "2x2_coupler":{
            "wl": _wl_sim, 
            "thickness": wg_height_nm, 
            "width": wg_width_nm,
        },
        "gc_through":{
            "wl": _wl_sim,
            "pol": wg_pol

        },
        "gc_cross":{
            "wl": _wl_sim,
            "pol": wg_pol

        }



    }


    S = _sim_circuit(**sim_kwargs)


    transmission_through = S["through", "input"]
    intensity_through = jnp.abs(transmission_through) ** 2
    intensity_through_np = np.array(intensity_through)
    _wl_nm = np.array(_wl_sim) * 1e3
    intensity_through_np = np.array(intensity_through)
    sim_value_plot_through = (
        np.clip(intensity_through_np, _log_floor, None)
        if _semilog
        else intensity_through_np
    )
    curve_label = ("Through (Simphony)")
    _sim_df_through = pl.DataFrame(
        {
            "wavelength_nm": _wl_nm,
            "value": intensity_through_np,
            "value_plot": sim_value_plot_through,
            "curve": [curve_label] * len(_wl_nm),
        }
    )


    # 4) After adding a second output to your layout, plot both through + cross.
    # <<<<<<< Updated upstream
    #     pass
    # =======
    transmission_cross = S["cross", "input"]
    intensity_cross = jnp.abs(transmission_cross) ** 2
    intensity_cross_np = np.array(intensity_cross)
    sim_value_plot_cross = (
        np.clip(intensity_cross_np, _log_floor, None)
        if _semilog
        else intensity_cross_np
    )
    curve_label = ("Cross (Simphony)")
    _sim_df_cross = pl.DataFrame(
        {
            "wavelength_nm": _wl_nm,
            "value": intensity_cross_np,
            "value_plot": sim_value_plot_cross,
            "curve": [curve_label] * len(_wl_nm),
        }
    )


    # Visualization
    _plot_rows: list[dict] = []
    _plot_rows.extend(_sim_df_through.to_dicts())
    _plot_rows.extend(_sim_df_cross.to_dicts()) # extending data to include cross output
    y_scale_obj = (
            alt.Scale(type="log", domain=[_log_floor, 1])
            if _semilog
            else alt.Scale(domain=[0, 1])
        )

    y_field = "value_plot" if _semilog else "value"
    chart = (
            alt.Chart(alt.Data(values=_plot_rows))
            .mark_line(point=True)
            .encode(
                x=alt.X("wavelength_nm", type="quantitative", title="Wavelength (nm)"),
                y=alt.Y(
                    y_field,
                    type="quantitative",
                    title="Power (log scale)" if _semilog else "Power",
                    scale=y_scale_obj,
                ),
                color=alt.Color("curve", type="nominal", title="Curve"),
                tooltip=[
                    alt.Tooltip("wavelength_nm", type="quantitative", title="Wavelength (nm)"),
                    alt.Tooltip("value", type="quantitative", title="Power"),
                    alt.Tooltip("curve", type="nominal", title="Curve"),
                ],
            )
        ).properties(title="MZI Transfer function", width=500, height=250).interactive()
    chart_out = mo.ui.altair_chart(chart)


    # Some anlaysis for status 
    status_badges_list = [
        f"ΔL = <strong>{_delta_length_um:.1f} µm</strong>",
        f"Measured FSR = <strong> {auto_fsr_from_curve(
        wl_nm=_wl_sim*1e3,
        y=intensity_through_np ,
        wl0_nm=_wl_0_um*1e3)["fsr_nm"] :.5f} nm </strong>",
        f"Predicted FSR = <strong>{fsr_estimate_nm(wl0_nm=_wl_0_um*1e3, ng=4.19,delta_L_um=_delta_length_um):.5f} nm</strong>"

    ]
    status_badges = badge_row(
        mo, status_badges_list, style="margin: 0.35rem 0 0.25rem 0;"
    )


    # Show the plots
    mo.vstack(
        [
            chart_out,
            status_badges,
        ]
    )
    # >>>>>>> Stashed changes
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <a id="export"></a>
    ## Export for submission

    Run this cell to export the final GDS to your openEBL submissions folder.
    """)
    return


@app.cell
def _(c, export_gds, mo):
    mo.stop(
        c is None,
        mo.md("No layout available yet.")
    )
    import pathlib
    assert c is not None, "Layout component 'c' is None — routing likely did not run"

    out = pathlib.Path(str(export_gds)).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)

    c.flatten()
    written = c.write_gds(out)
    mo.md(f"Wrote: `{written}`")
    return


if __name__ == "__main__":
    app.run()
