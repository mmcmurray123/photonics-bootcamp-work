
import numpy as np
import sax
import jax.numpy as jnp
from simphony.libraries import siepic
import polars as pl
import altair as alt
from _notebook_template import badge_row, download_csv_button

def _local_maxima_indices(y: np.ndarray) -> np.ndarray:
    """Return indices i where y[i] is a strict local maximum."""
    y = np.asarray(y, dtype=float).reshape(-1)
    if y.size < 3:
        return np.array([], dtype=int)
    left = y[1:-1] > y[:-2]
    right = y[1:-1] >= y[2:]
    idx = np.where(left & right)[0] + 1
    return idx.astype(int)

def auto_fsr_from_curve(
    *,
    wl_nm: np.ndarray,
    y: np.ndarray,
    wl0_nm: float) -> dict:
    """
    Detect adjacent maxima and estimate FSR near wl0.

    Returns keys:
      ok: bool
      message: str
      lam1_nm, lam2_nm, fsr_nm: float|None
      n_peaks: int
    """
    wl_nm = np.asarray(wl_nm, dtype=float).reshape(-1)
    y = np.asarray(y, dtype=float).reshape(-1)
    if wl_nm.size != y.size or wl_nm.size < 5:
        return {
            "ok": False,
            "message": "Curve data unavailable (need arrays of the same length).",
            "lam1_nm": None,
            "lam2_nm": None,
            "fsr_nm": None,
            "n_peaks": 0,
        }

    idx = _local_maxima_indices(y)
    if idx.size < 2:
        return {
            "ok": False,
            "message": "Could not find at least two maxima (try increasing ΔL or spectrum span).",
            "lam1_nm": None,
            "lam2_nm": None,
            "fsr_nm": None,
            "n_peaks": int(idx.size),
        }

    # Filter out maxima that are effectively flat due to numerical issues.
    y_min = float(np.nanmin(y))
    y_max = float(np.nanmax(y))
    y_rng = max(y_max - y_min, 0.0)
    eps = 1e-9 if y_rng == 0 else 1e-6 * y_rng
    idx = np.array([i for i in idx if (y[i] - max(y[i - 1], y[i + 1])) > eps], dtype=int)
    if idx.size < 2:
        return {
            "ok": False,
            "message": "Found maxima but they are too flat to measure reliably.",
            "lam1_nm": None,
            "lam2_nm": None,
            "fsr_nm": None,
            "n_peaks": int(idx.size),
        }

    peaks_nm = wl_nm[idx]
    peaks_nm = peaks_nm[np.argsort(peaks_nm)]
    if peaks_nm.size < 2:
        return {
            "ok": False,
            "message": "Could not compute peak spacing (unexpected).",
            "lam1_nm": None,
            "lam2_nm": None,
            "fsr_nm": None,
            "n_peaks": int(peaks_nm.size),
        }

    mids = (peaks_nm[:-1] + peaks_nm[1:]) / 2.0
    k = int(np.argmin(np.abs(mids - float(wl0_nm))))
    lam1 = float(peaks_nm[k])
    lam2 = float(peaks_nm[k + 1])
    fsr = float(abs(lam2 - lam1))

    return {
        "ok": True,
        "message": "OK",
        "lam1_nm": lam1,
        "lam2_nm": lam2,
        "fsr_nm": fsr,
        "n_peaks": int(peaks_nm.size),
    }


def fsr_estimate_nm(*, wl0_nm: float, ng: float, delta_L_um: float) -> float | None:
    if wl0_nm <= 0 or ng <= 0 or delta_L_um <= 0:
        return None
    return wl0_nm**2/(ng*delta_L_um*1e3)