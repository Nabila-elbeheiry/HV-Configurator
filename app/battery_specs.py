"""
Battery specifications for a single module.
All values are per battery module and used to compute pack totals.
"""

# Voltage (Volts)
V_NOM = 25.6       # Nominal voltage
V_MAX = 28.0       # Maximum voltage

# Capacity and Energy
CAPACITY_AH = 105      # Amp-hours
ENERGY_KWH = 2.7       # Kilowatt-hours (Nominal)

# Continuous ratings
CONT_POWER_KW = 3.0    # Continuous power in kilowatts
CONT_CURRENT_A = 118   # Continuous current in Amps

# Peak ratings
PEAK_POWER_KW = 7.7    # Peak power (<60 sec) in kilowatts
PEAK_CURRENT_A = 299   # Peak current (<60 sec) in Amps

# Scalability
MAX_MODULES = 32       # Maximum number of modules allowed



#---------------------------------------------------------------
"""
PDM specs
"""


PDM_CURRENT_LIMIT_A = 350  # per-PDM continuous current limit (A) 

