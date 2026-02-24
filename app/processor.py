import math
# Import data from app.battery_specs
from app.battery_specs import (
    V_NOM, V_MAX,
    CAPACITY_AH, ENERGY_KWH,
    CONT_POWER_KW, CONT_CURRENT_A,
    PEAK_POWER_KW, PEAK_CURRENT_A,
    PDM_CURRENT_LIMIT_A,
)



# ADD
def compute_pack(series: int, parallel: int) -> dict:
    """
    Compute full pack metrics for s (series) and p (parallel).
    Returns raw values (no rounding/formatting).
    """

    # Config string
    config = f"{series}s{parallel}p"

    # Voltage (series raises voltage)
    voltage_nominal = series * V_NOM
    voltage_max = series * V_MAX

    # Capacity & Energy
    # - Parallel raises Ah; energy is additive across all modules (s * p)
    capacity_ah = parallel * CAPACITY_AH
    energy_kwh = series * parallel * ENERGY_KWH

    # Continuous current & power (sum across parallel strings)
    cont_current_a = parallel * CONT_CURRENT_A

    # --- Auto PDM sizing (cap at 2), and “current-limited” flag ---
    pdm_auto_qty = 1
    current_limited = False
    if isinstance(PDM_CURRENT_LIMIT_A, (int, float)) and PDM_CURRENT_LIMIT_A > 0:
        needed = math.ceil(cont_current_a / PDM_CURRENT_LIMIT_A)
        pdm_auto_qty = max(1, min(needed, 2))  # Enforce bounds: at least 1, at most 2 per your design
        # If even two PDMs can’t carry the continuous current, note that
        current_limited = (needed > 2)


    # Placeholder for the user’s explicit choice (set later in HomePage)
    pdm_qty = None

    # Continuous power directly based on per-module rating
    cont_power_kw_nom = series * parallel * CONT_POWER_KW
    cont_power_kw_max = series * parallel * CONT_POWER_KW

    # Peak metrics (only if we have a valid spec)
    peak_current_a = None
    peak_power_kw = None


    if isinstance(PEAK_CURRENT_A, (int, float)) and PEAK_CURRENT_A > 0:
         # Only calculate peak current, no power computations
        peak_current_a = parallel * PEAK_CURRENT_A

    elif isinstance(PEAK_POWER_KW, (int, float)) and PEAK_POWER_KW > 0:
        # If only peak power per module is provided, scale by s * p (approx)
        peak_power_kw_nom = series * parallel * PEAK_POWER_KW
  

    return {
        "series": series,
        "parallel": parallel,
        "config": config,

        # Voltage
        "voltage_nominal": voltage_nominal,
        "voltage_max": voltage_max,

        # Capacity & Energy
        "capacity_ah": capacity_ah,
        "energy_kwh": energy_kwh,

        # Continuous current & power
        "cont_current_a": cont_current_a,
        "cont_power_kw_nom": cont_power_kw_nom,
        "cont_power_kw_max": cont_power_kw_max,

        # Peak (optional fields; may be None)
        "peak_current_a": peak_current_a,
        "peak_power_kw": peak_power_kw,

        "pdm_auto_qty": pdm_auto_qty,  # auto-calculated (1 or 2)
        "pdm_qty": pdm_qty,            # will be set after user picks; None for now

    }
