#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "marimo>=0.18.0",
#   "pyzmq",
#   "simphony==0.7.3",
#   "jax[cpu]",
#   "sax",
#   "matplotlib",
# ]
# ///

import marimo

__generated_with = "0.18.4"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    import marimo as mo

    from _assignment_template import _ensure_lessons_on_path, load_lesson_template

    from textwrap import dedent as _dedent

    _ensure_lessons_on_path()
    inject_css, _make_doc_helpers, _make_health_refresh_button, header = load_lesson_template()
    inject_css(mo)

    header(
        mo,
        title="HW04 — Ring resonators (Simphony + design)",
        subtitle=(
            "Simulate ring resonators, measure FSR and Q, and design an add-drop ring."
        ),
        badges=["Week 4", "Homework", "Rings", "Simphony"],
        toc=[
            ("Overview", "overview"),
            ("Part A — Simulate 3 radii + measure FSR", "part-a"),
            ("Part B — Design for target FSR + estimate m", "part-b"),
            ("Part C — Add-drop ring + critical coupling + Q", "part-c"),
            ("Part D — Layout add-drop filter + DRC", "part-d"),
            ("Submission", "submit"),
        ],
        build="2026-01-28",
    )

    mo.callout(mo.md("Problem set (no solutions)."), kind="info")

    mo.md(
        _dedent(
            r"""
            <a id="overview"></a>
            ## Overview

            Four tasks:
            1. Simulate a ring resonator (3 radii) and measure the FSR.
            2. Design a ring for a target FSR and estimate the mode number near 1550 nm.
            3. Design an add-drop ring, attempt critical coupling, and estimate Q.
            4. Lay out an add-drop filter with grating couplers and pass DRC.
            """
        ).strip()
    )
    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    from textwrap import dedent as _dedent

    mo.md(
        _dedent(
            r"""
            <a id="part-a"></a>
            ## Part A — Simulate 3 radii, measure FSR

            Simulate an ideal all-pass ring resonator in Simphony for three radii.
            From the plots, measure the FSR near 1550 nm and compare to the analytic result from class.
            """
        ).strip()
    )
    return


@app.cell
def _(mo):
    from textwrap import dedent as _dedent

    mo.md(
        _dedent(
            r"""
            ### Part A deliverables

            - Plot transmission vs wavelength for 3 radii.
            - Report measured FSR for each radius.
            - Report analytic FSR for each radius and percent error.

            Helpful imports:

            ```python
            from jax import config
            config.update("jax_enable_x64", True)

            import jax.numpy as jnp
            import sax
            from simphony.libraries import ideal
            import matplotlib.pyplot as plt
            ```
            """
        ).strip()
    )
    return


@app.cell
def _():
    # , Thoeretical FSR = {round(center_wavelength_nm**2 / (4.19 * 2*np.pi*radius_nm),2)} nm


    from jax import config
    config.update("jax_enable_x64", True)
    import polars as pl
    import jax.numpy as jnp
    import sax
    import matplotlib.pyplot as plt
    from simphony.libraries import siepic, ideal
    import inspect; 
    import numpy as np
    import altair as alt
    from scipy.signal import find_peaks
    import math


    def calc_theoretical_fsr_um(center_w_um, ng, r_um):
            return center_w_um**2/(ng*2*np.pi*r_um)

    ng = 4.19
    wv_min_um = 1.54
    wv_max_um = 1.56
    center_wavelength_um = (wv_max_um + wv_min_um) / 2
    center_wavelength_nm = center_wavelength_um * 1e3
    num_points = 5000
    wavelengths_um = jnp.linspace(wv_min_um, wv_max_um, num_points)
    wavelengths_nm = wavelengths_um * 1e3
    nm_per_index = abs(wv_min_um*1e3 - wv_max_um*1e3) / num_points
    print(nm_per_index)
    print(nm_per_index**-1)

    neff = 2.5
    keff_per_um = 2*np.pi * neff / center_wavelength_um
    def partA():
        # log or not
        semilog = True
        log_floor = float(1e-6)

        # WAVELENGTHS



        # HALF RING

        pol='te'
        gap_nm = 100 # 100 works for 3,5,10
        ng = 4.19
        radii_um_ = [40,45,50]

        ring_circuit, _ = sax.circuit(
                netlist={
                    "instances": {
                        "dc": "coupler",
                        "loop": "waveguide",
                    },
                    "connections": {
                        # Close the ring loop between the two ring-side coupler ports.
                        "dc,o2": "loop,o0",
                        "loop,o1": "dc,o3",
                    },
                    "ports": {
                        "input": "dc,o0",
                        "through": "dc,o1",
                    },
                },
                models={
                    "coupler": ideal.coupler,
                    "waveguide": ideal.waveguide,
                },
            )
        fig_ideal, axs_ideal = plt.subplots(3, 1, sharex=True, figsize=(8, 6))
        for i_r, r_ideal in enumerate(radii_um_):
            radius_um_ideal = r_ideal
            radius_nm_ideal = radius_um_ideal * 1e3
            coupling_length = 10
            S_ = ring_circuit(
                wl=wavelengths_um,
                dc={
                    "coupling": 0.1,
                    "loss": 0.0,
                },
                loop={
                    "wl0": center_wavelength_um,
                    "neff": neff,
                    "ng": ng,
                    "length": 2*np.pi*radius_um_ideal,
                    "loss":0.1,
                },
            )


            # post processing
            # measure fsr
            intensity = np.abs(S_['through', 'input'])**2
            peak_indices, _ = find_peaks(-intensity, height=-0.99)
            measured_fsr_nm = np.mean(np.diff(wavelengths_nm[peak_indices]))
            axs_ideal[i_r].plot(wavelengths_nm, intensity, label=f"through {r_ideal} um")

            theory_fsr_um = calc_theoretical_fsr_um(center_wavelength_um, ng, radius_um_ideal)
            # axs_all_pass[i].plot(wavelengths_nm, np.abs(S_['input', 'drop'])**2, label=f"drop {r} um")
            axs_ideal[i_r].set_title(f"R = {r_ideal} um, Measured FSR = {round(measured_fsr_nm,5)} nm, Theoretical FSR {round(theory_fsr_um*1e3, 5)} nm, Percent Error: {100*abs(round((measured_fsr_nm-theory_fsr_um*1e3)/(theory_fsr_um*1e3),5))}%")
            axs_ideal[i_r].set_xlabel("Wavelength (nm)")
            axs_ideal[i_r].legend(loc="best") 


        fig_ideal.tight_layout()  # leave room on the right for legend        
        plt.show()

    partA()





    return (
        calc_theoretical_fsr_um,
        center_wavelength_nm,
        center_wavelength_um,
        find_peaks,
        ideal,
        keff_per_um,
        math,
        neff,
        ng,
        np,
        plt,
        sax,
        wavelengths_nm,
        wavelengths_um,
    )


@app.cell(hide_code=True)
def _(mo):
    from textwrap import dedent as _dedent

    mo.md(
        _dedent(
            r"""
            <a id="part-b"></a>
            ## Part B — Design for target FSR

            Pick a target FSR near 1550 nm. Choose a ring radius that meets it (first pass),
            then estimate the mode number near 1550 nm (m).
            """
        ).strip()
    )
    return


@app.cell
def _(mo):
    from textwrap import dedent as _dedent

    mo.md(
        _dedent(
            r"""
            ### Part B deliverables

            - Target FSR and chosen radius.
            - Estimated m near 1550 nm (value + nearest integer).
            """
        ).strip()
    )
    return


@app.cell
def _(keff_per_um, ng, np):
    target_fsr_nm = 2.28
    target_fsr_um = target_fsr_nm*1e-3
    center_w_um = 1.55

    def calc_r_necessary_um(center_w_um, ng, fsr_um):
        return center_w_um**2/(ng*2*np.pi*fsr_um)


    r_needed_um = calc_r_necessary_um(center_w_um, ng, target_fsr_um) 
    print('target fsr: ', target_fsr_um, ' um', ' Chosen R: ', r_needed_um, ' um')

    estimated_mode_number = int(keff_per_um * r_needed_um)

    print('estimated mode number: ', estimated_mode_number)
    return


@app.cell(hide_code=True)
def _(mo):
    from textwrap import dedent as _dedent

    mo.md(
        _dedent(
            r"""
            <a id="part-c"></a>
            ## Part C — Add-drop ring + critical coupling + Q

            Design an **add-drop ring resonator** and simulate both **through** and **drop** ports.

            Goals:
            - Adjust coupling to attempt **critical coupling** (largest on-resonance extinction in the through port).
            - Estimate the **loaded Q** from your simulated spectrum (from the linewidth).
            - Compare your measured Q to an analytic estimate from class.

            ### Part C deliverables

            - Through + drop spectra for your add-drop ring (axes labeled).
            - A short note describing how you tuned coupling and whether you achieved near-critical coupling.
            - Q from the plot and your analytic Q estimate (with assumptions stated).
            """
        ).strip()
    )
    return


@app.cell
def _(mo, np):
    loss_wg = - 10*np.log10(0.95)

    print('We will slide one of the couplers coupling coefficients to pretend to simualte gap distance on the ideal couplers')
    coupling = mo.ui.slider(
        start=0.0,
        stop=1.0,
        step=0.01,
        value=0.21,
        label="Coupling coefficient"
    )

    coupling2 = 0.2
    coupling

    return coupling, coupling2, loss_wg


@app.cell
def _(
    calc_theoretical_fsr_um,
    center_wavelength_nm,
    center_wavelength_um,
    coupling,
    coupling2,
    find_peaks,
    ideal,
    loss_wg,
    math,
    neff,
    np,
    plt,
    sax,
    wavelengths_nm,
    wavelengths_um,
):
    def partC(coupling, graph=True, get_fwhm=False):
        # log or not
        semilog = True
        log_floor = float(1e-6)

        # WAVELENGTHS


        # print(sax.get_ports(ideal.coupler))
        # print(sax.get_ports(ideal.waveguide))
        # HALF RING

        pol='te'
        gap_nm = 100 # 100 works for 3,5,10
        ng = 4.19
        radii_um_ = [40]

        ring_circuit, _ = sax.circuit(
                netlist={
                    "instances": {
                        "dc_bottom": "coupler",
                        "wgL": "waveguide",
                        "dc_top": "coupler",
                        "wgR": "waveguide"
                    },
                    "connections": {
                        # o3 of top connected 
                        # to o2 of bottom
                        "dc_bottom,o2": "wgL,o0",
                        "dc_top,o3": "wgL,o1",

                        # o3 of bottom connected 
                        # to o2 of top
                        "dc_bottom,o3":"wgR,o0",
                        "dc_top,o2": "wgR,o1",
                    },
                    "ports": {

                        "input": "dc_bottom,o0",
                        "through": "dc_bottom,o1",
                        "add": "dc_top,o2",
                        "drop": "dc_top,o1"
                    },
                },
                models={
                    "coupler": ideal.coupler,
                    "waveguide": ideal.waveguide,
                },
            )



        for i_r, r_ideal in enumerate(radii_um_):
            radius_um_ideal = r_ideal
            radius_nm_ideal = radius_um_ideal * 1e3
            S_ = ring_circuit(
                wl=wavelengths_um,
                dc_bottom={
                    "coupling": coupling,
                    "loss": 0,
                },
                dc_top={
                    "coupling": coupling2,
                    "loss": 0,
                },
                wgL={
                    "wl0": center_wavelength_um,
                    "neff": neff,
                    "ng": ng,
                    "length": 2*np.pi*radius_um_ideal / 2,
                    "loss":loss_wg,
                },
                wgR={
                    "wl0": center_wavelength_um,
                    "neff": neff,
                    "ng": ng,
                    "length": 2*np.pi*radius_um_ideal / 2,
                    "loss":loss_wg,
                },
            )



            # post processing
            # measure fsr

            if graph:

                fig_ideal, axs_ideal = plt.subplots(len(radii_um_), 1, sharex=True, figsize=(8, 6))


                try:
                    len(axs_ideal)
                    has_length = True
                except TypeError:
                    has_length = False

                if has_length:
                    axes = axs_ideal[i_r]
                else:
                    axes = axs_ideal


                peak_indices, _ = find_peaks(-np.abs(S_['input', 'through'])**2, height=-0.99)
                np.mean(np.abs(S_['input', 'through'][peak_indices]))
                measured_fsr_nm = np.mean(np.diff(wavelengths_nm[peak_indices]))

                axes.plot(wavelengths_nm, np.abs(S_['input', 'through'])**2, label=f"through {r_ideal} um")
                theory_fsr_um = calc_theoretical_fsr_um(center_wavelength_um, ng, radius_um_ideal)
                axes.plot(wavelengths_nm, np.abs(S_['input', 'drop'])**2, label=f"drop {r_ideal} um")
                axes.set_title(f"R = {r_ideal} um, Measured FSR = {round(measured_fsr_nm,5)} nm, Theoretical FSR {round(theory_fsr_um*1e3, 5)} nm, Percent Error: {100*abs(round((measured_fsr_nm-theory_fsr_um*1e3)/(theory_fsr_um*1e3),5))}%")

                axes.plot(wavelengths_nm, np.abs(S_['input', 'add'])**2, label=f"add {r_ideal} um", ls='--')
                axes.set_xlabel("Wavelength (nm)")
                axes.legend(loc="best")

                if get_fwhm:
                    # 1. Calculate intensity once
                    intensity = np.abs(S_['input', 'drop'])**2
                    max_idx = np.argmax(intensity)
                    half_max = intensity[max_idx] / 2.0

                    # 2. Isolate the region to the left and right of the peak
                    left_side = intensity[:max_idx]
                    right_side = intensity[max_idx:]

                    # 3. Find the crossings closest to the peak
                    # For the left: find indices where intensity < half_max, take the last one
                    left_crossings = np.where(left_side < half_max)[0]
                    idx_l = left_crossings[-1] if left_crossings.size > 0 else 0

                    # For the right: find indices where intensity < half_max, take the first one
                    right_crossings = np.where(right_side < half_max)[0]
                    idx_r = (right_crossings[0] + max_idx) if right_crossings.size > 0 else (len(intensity) - 1)
                    axes.axvline(x=wavelengths_nm[idx_r], color='yellow', ls='dashed')
                    axes.axvline(x=wavelengths_nm[idx_l], color='yellow', ls='dashed')
                    axes.axvline(x=wavelengths_nm[max_idx], color='red', ls='dashed')


                    print('QL measured: ', wavelengths_nm[max_idx]/(wavelengths_nm[idx_r] -wavelengths_nm[idx_l] ) )

                    print('FWHM: ', wavelengths_nm[idx_r] -wavelengths_nm[idx_l])

                    loss_db_per_m = loss_wg * 100.0
                    alpha_np_per_m = loss_db_per_m * math.log(10.0) / 10.0
                    lambda0_m = center_wavelength_nm * 1e-9
                    qi = (2.0 * np.pi * ng) / (alpha_np_per_m * lambda0_m * coupling**2)
                    # print(loss_wg)
                    print('QL estimate, ', qi/2 ,'This is a rough estimate\n, the Qi will be more than the total Qi. It is still very large, which tells me that the QL is much much smaller because of coupling in two regions')

                    # Extract the coupling used in the simulation
                    k_sq = coupling**2 # Power coupling coefficient

                    # Calculate coupling Q (for one coupler) 
                    qc = (2 * np.pi * ng * (2 * np.pi * radius_um_ideal * 1e-6)) / (lambda0_m * k_sq)

                    # In a symmetric add-drop at critical coupling:
                    # 1/QL = 1/Qi + 2/Qc
                    ql_total_estimate = 1 / ( (1/qi) + (2/qc) )

                    print(f"Refined QL Estimate (after gemini gave me a ballpark Q value for the couplre, based on the coupling coefficient, and when you take into account the two couplers, you reduce the ql estimate much lower value): {ql_total_estimate}")

                    # print(qi/2)



                    # max_index =  np.argmin(intensity_drop - np.max(intensity_drop[0:h))
                    # print(half_max_index.size)
                    # print('here')

                    # print('measured fsr / 2')
                    # print(measured_fsr_nm / 2)
                    # print('nm_per_index')
                    # print(nm_per_index)
                    # print('index_per_nm')
                    # print(nm_per_index**-1)




                return np.abs(S_['input', 'through'])**2, np.abs(S_['input', 'drop'])**2,fig_ideal, axs_ideal



            else:
                return np.abs(S_['input', 'through'])**2, np.abs(S_['input', 'drop'])**2,None, None




    def post_process():


        _,_, fig, ax = partC(coupling.value, graph=True, get_fwhm=False)


        coupling_values = np.linspace(0.1,0.5, 100)

        through_vals = np.zeros_like(coupling_values, dtype=object)
        drop_vals = np.zeros_like(coupling_values,dtype=object)

        for c_idx,c in enumerate(coupling_values):
            through_vals[c_idx], drop_vals[c_idx], _,_ = partC(c, graph=False)


        min_through = np.zeros_like(coupling_values)
        max_drop = np.zeros_like(coupling_values)
        for idx in range(len(through_vals)):
            peak_indices, _ = find_peaks(drop_vals[idx], height=0.8)
            if peak_indices.size > 0:
                min_through[idx] = np.mean(through_vals[idx][peak_indices])
                max_drop[idx] = np.mean(drop_vals[idx][peak_indices])
            else:
                min_through[idx] = None
                max_drop[idx] = None



        minimum_coupling, _ = find_peaks(-min_through, height=-0.025)

        plt.figure()
        plt.scatter(coupling_values, min_through)
        plt.title(r"$\text{Coupling Coefficients, minimum at } \kappa = $" + str(coupling_values[minimum_coupling][0]))
        plt.ylabel("Through Transmission")
        plt.xlabel(r"$\kappa_{\text{bottom directional coupler}}$")

        print('I achieved critical coupling\nby adjusting the coupling coefficient of one of the directional\ncouplers given a certain loss in the waveguides until the through dips reached\ntheir minimum. As you see in the graph, I numericaly \nsolved for that minimum as well')

        _,_, fig, ax = partC(coupling_values[minimum_coupling][0], graph=True, get_fwhm=True)
        plt.show()





    # Quality factor stuff
    # the estimate


    # measuring the full_width at half maximum







    post_process()




    return


@app.cell(hide_code=True)
def _(mo):
    from textwrap import dedent as _dedent

    mo.md(
        _dedent(
            r"""
            <a id="part-d"></a>
            ## Part D — Layout add-drop filter + DRC

            Lay out an **add-drop ring filter** with **grating couplers** (input, through, drop).
            Export a GDS and make sure it passes all DRC checks.

            ### Part D deliverables

            - GDS of your add-drop filter with grating couplers.
            - A DRC report showing 0 items.
            - A screenshot of the layout.
            """
        ).strip()
    )
    return


@app.cell
def _(math, mo):
    def _():
        from io import BytesIO  # <--- Add this import

        username = "ring_resonator"
        openebl_path = "openEBL-2026-02"
        gc_gds = "SiEPIC_EBeam_PDK/klayout/EBeam/gds/EBeam/ebeam_gc_te1550.gds"
        gc_cell = "ebeam_gc_te1550"

        export_gds = f"{openebl_path}/submissions/EBeam_{username}.gds"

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

        gc_path = pathlib_hw.Path(gc_gds)

        # clear cache
        gf.clear_cache()

        # set pdk 
        if hasattr(gf, "gpdk") and hasattr(gf.gpdk, "PDK"):
            gf.gpdk.PDK.activate()
        else:
            gf.pdk.get_generic_pdk().activate()
            print()


        # Grating coupler - ALREADY CORRECT    
        gc = import_gds(gc_path, cellname=gc_cell, rename_duplicated_cells=True)  
        add_ports_from_markers_center(gc, pin_layer=LAYERS.PINREC, port_layer=LAYERS.SI)  
        auto_rename_ports_orientation(gc)  
        # gc.remove_layers(layers=[LAYERS.PINREC, LAYERS.DEVREC], recursive=True)  # ← This was already correct  
        gc.name = f"{gc_cell}_gc"



        # create the ring component
        ring = gf.components.ring_double(
            gap=0.2, 
            length_x=4.0, 
            length_y=4.0, 
            bend='bend_euler', 
            straight='straight', 
            coupler_ring='coupler_ring', 
            cross_section=gf.cross_section.strip(layer=LAYERS.SI, width=0.5))


        # For debugging ring ports:  
        print("Ring Double :")  
        for p in ring.ports:  # Use 'p' instead of 'port'  
            print(f"  {p.name}: orientation={p.orientation}, type={p.port_type}")



        gc_port_name = "oE0"  
        gc_port = gc.ports[gc_port_name]  
        rotation = (180 - gc_port.orientation) % 360  
        if rotation:  
            gc_rotated = gf.functions.rotate(gc, rotation)  
        else:  
            gc_rotated = gc  

        def select_double_ring_ports(ports):  
            """Select the 4 ring optical ports."""  
            return [ports[name] for name in ["o1", "o2", "o3", "o4"] if name in ports]  


        ring_ports = ring.ports
        if hasattr(ring.ports, "get") and all(name in ring.ports for name in ("o1", "o2", "o3")):
            ring_input = ring.ports["o1"]
            ring_out_through = ring.ports["o2"]
            ring_out_drop = ring.ports["o3"]
        else:
            optical_ports = [
                p for p in ring_ports if getattr(p, "port_type", None) in (None, "optical")
            ]
            ring_ports = optical_ports or ring_ports
            ring_input = min(ring_ports, key=lambda p: p.center[0])
            ring_outputs = [p for p in ring_ports if p is not ring_input]
            ring_outputs = sorted(ring_outputs, key=lambda p: p.center[1])
            if len(ring_outputs) >= 2:
                ring_out_cross, ring_out_through = ring_outputs[0], ring_outputs[-1]
            else:
                ring_out_through = ring_outputs[0]
                ring_out_cross = ring_outputs[0]


        port_names = [ring_input.name, ring_out_through.name, ring_out_cross.name]  


        c = gf.routing.add_fiber_array(  
            component=ring,  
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


        # import math
    
        # def add_si_stitches(comp, ports, layer=(1, 0), length=0.3):
        #     # length in um; make it small but > your dbu quantization
        #     for p in ports:
        #         cx, cy = p.center
        #         w = float(getattr(p, "width", 0.5))
        #         theta = math.radians(float(p.orientation))
    
        #         # unit vectors: along port normal (nx, ny) and tangent (tx, ty)
        #         nx, ny = math.cos(theta), math.sin(theta)
        #         tx, ty = -ny, nx
    
        #         L = length
        #         W = w
    
        #         # rectangle corners around center, length along normal, width along tangent
        #         pts = [
        #             (cx - nx*L/2 - tx*W/2, cy - ny*L/2 - ty*W/2),
        #             (cx + nx*L/2 - tx*W/2, cy + ny*L/2 - ty*W/2),
        #             (cx + nx*L/2 + tx*W/2, cy + ny*L/2 + ty*W/2),
        #             (cx - nx*L/2 + tx*W/2, cy - ny*L/2 + ty*W/2),
        #         ]
        #         comp.add_polygon(pts, layer=layer)
    
        # # Example: stitch only the grating coupler ports in the final routed component
        # gc_ports = [p for p in c.ports if p.name.startswith("o")]  # adjust if needed
        # add_si_stitches(c, gc_ports, layer=LAYERS.SI, length=0.4)
    


        # # After add_fiber_array, check what layers exist  
        # from gdsfactory.functions import get_layers


        fig = c.plot()



        if fig is None:
            import matplotlib.pyplot as plt
            print('here')
            fig = plt.gcf()
        buf = BytesIO()
        fig.savefig(buf,format="png", bbox_inches="tight")
        buf.seek(0)
        preview = mo.vstack(
            [
                mo.md("### Layout preview (ring + grating couplers)"),
                mo.image(buf),
            ]
        )


        return preview, c, export_gds


    preview, c , export_gds = _()

    mo.stop(
        c is None,
        mo.md("No layout available yet.")
    )
    import gdsfactory as gf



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

    pad = 40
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
    import pathlib
    assert c is not None, "Layout component 'c' is None — routing likely did not run"

    out = pathlib.Path(str(export_gds)).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)

    c.flatten()
    written = c.write_gds(out)
    mo.md(f"Wrote: `{written}`")

    # Generate connectivity error markers to see the exact overlap location  
    lyrdb = c.connectivity_check(port_types=["optical", "elecctrical"])  

    # Save error markers for KLayout  
    filepath = gf.config.home / "errors.lyrdb"  
    lyrdb.save(str(filepath))  

    # Open in KLayout with error markers highlighted  
    gf.show(c, lyrdb=filepath)
    c.pprint_ports()
    print()

    return


@app.cell
def _():
    return


@app.cell
def _():
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
