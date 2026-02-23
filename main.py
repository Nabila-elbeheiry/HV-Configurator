# main.py creates a QApplication (the app runtime) and then creates your MainWindow.
# Applies your global style sheet

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from .main_window import MainWindow
# -adds yproject root to sys.path ---
PROJECT_ROOT = Path(__file__).resolve().parents[2]  # goes two folders up to 'HV project v2'
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))



if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()		# THIS is where your instance is created 
    win.show()				# MainWindow.show() makes the window visible.
    sys.exit(app.exec())	# app.exec() starts Qt’s event loop — from this moment, Qt is listening for user input, resizing, painting, etc.
