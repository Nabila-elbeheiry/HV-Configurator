##Create      by: Nabila Elbeheiry 
##Created     on: 09.10.2025
##Last edited by: Nabila Elbeheiry 
##Last edited on: 09.10.2025


*********************************************************
<project-root>/
├─ gui_main.py                     # GUI entry point
├─ main.py                         # CLI or alternate entry point
│
├─ build/                          # Auto-created by PyInstaller during build
│   └─ ...                         # Temporary build files
│
├─ dist/                           # Final packaged executable
│   └─ BatteryConfigGUI.exe        # Single-file executable to share
│
├─ app/
│  ├─ __init__.py
│  ├─ battery_specs.py             # Per-module constants (V, Ah, kW, etc.)
│  └─ processor.py                 # compute_pack(series, parallel) → dict
│
└─ gui/
   ├─ __init__.py
   ├─ app_window.py                 # Main window + navigation router
   │
   └─ pages/
      ├─ __init__.py
      ├─ home_page.py               # User inputs (series, parallel) + Compute button
      └─ result_page.py             # Displays configuration, voltage, power, etc.
