"""
Defines your main app window (QMainWindow)
Holds layout containers (sidebar, topbar, content area)
Manages page switching (e.g., using QStackedWidget)
Connects navigation buttons to the right page
"""

from PySide6.QtCore import Qt                                           # Brings in core Qt constants/utilities (e.g., cursors, alignment flags).
from PySide6.QtWidgets import (
	QMainWindow, QWidget, QFrame, QPushButton, QLabel,
	QHBoxLayout, QVBoxLayout, QStackedWidget, QSizePolicy, QStatusBar,
	QGroupBox, QRadioButton, QButtonGroup, 
)  #Imports the widgets and layouts you’ll use:
from .utils.app_state import AppState
#from PySide6.QtCore import QObject  # only if your editor complains about type hints
#from PySide6.QtCore import Signal



# --------------------------------------------------------------------------------
# ---- Import your pages (make sure each file defines the class shown here) ----
from .pages.welcome_page import WelcomePage
from .pages.home_page import HomePage
from .pages.config_page import ConfigPage
from .pages.overview_page import OverviewPage
from .pages.bom_page import BomPage
from .pages.schematic_page import SchematicPage


class NavButton(QPushButton):                                               #Helper to style sidebar buttons consistently
	def __init__(self, text, *, checkable=True, parent=None):               #Constructor (runs automaticalli every time you create a bottom)
																			#create a push button with label text. Pass optional parent.
																			#text → The text label that will appear on the button.
																			#parent → (Optional) The widget that this button belongs to (e.g., the sidebar frame).
																			#In Qt, every widget has a parent (the container that holds it). 
																			#This helps with layout, memory management, and automatic cleanup.
																			#If you don’t specify a parent here, the button just exists until it’s added to a layout 
																			#then Qt automatically sets the parent.
		super().__init__(text, parent)
		self.setCheckable(checkable)                                        #Allows the button to stay “pressed” (toggled) to indicate the active page.
		self.setCursor(Qt.PointingHandCursor)                               #Show a hand cursor when hovering.
		self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)        #Make the button expand horizontally but keep a fixed height (≥36 px).
		self.setMinimumHeight(36)
		# Very light inline style (you can move all this into theme/style.qss later)
		self.setStyleSheet("""
			QPushButton {
				text-align: left;
				padding: 8px 12px;
				border-radius: 8px;
				border: 1px solid transparent;
				color: #222;
				background: transparent;
				font-size: 14px;
			}
			QPushButton:hover {
				background: #f1f3f5;
			}
			QPushButton:checked {
				background: #e7f1ff;
				border: 1px solid #b6d4fe;
			}
		""")


class MainWindow(QMainWindow):                                                      #App’s main frame.
	def __init__(self):
		super().__init__()



		self.setWindowTitle("HV Configurator — UI (Qt)")                                    #Window title and initial size.
		self.resize(1200, 780)

		self.state = AppState()         # Creates a shared object lives inside MainWindow and acts as a “memory” or shared cache for the whole application while running.
										# By keeping one central object (self.state), every page can talk indirectly through this shared state 
										# instead of trying to pass values between each other.


		# ------------------------------------------------------------------------------------------
		# ------------------------------------------------------------------------------------------
		# ============ Root layout ============ 
		# creates the foundational window and layout for a PyQt application
		# It establishes a main widget, assigns it a horizontal layout, and defines the margins and spacing for that layout
		root = QWidget()                                    # most basic building block for all user interface objects in Qt. 
															# It provides a blank, rectangular area on which you can add other widgets and layouts
		root_layout = QHBoxLayout(root)                     # arranges widgets in a horizontal row, from left to right.
		root_layout.setContentsMargins(12, 12, 12, 12)      # sets the size of the margin around the edge of the layout
		root_layout.setSpacing(12)                          # This method controls the amount of empty space between adjacent widgets inside the layout.

		# ============ Sidebar ============
		# set of instructions for building a graphical user interface (GUI) element called a "Sidebar" using a framework like PyQt. 
		sidebar = QFrame()                                      # This creates an instance of the QFrame class, which serves as the container widget for the sidebar.
																# QFrame is a base class for widgets that have a frame and is often used for grouping other widgets.
		sidebar.setObjectName("Sidebar")                        # This assigns the string "Sidebar" as the object name for the QFrame
		sidebar.setFixedWidth(220)

		s_layout = QVBoxLayout(sidebar)                         # This creates an instance of QVBoxLayout, a layout manager that arranges widgets vertically
																# The sidebar is passed as the parent widget: the layout will manage the geometry of all widgets added to it
		s_layout.setContentsMargins(12, 12, 12, 12)
		s_layout.setSpacing(8)
		# Sidebar title at the top, with simple styling.
		title = QLabel("HV Configurator")
		title.setStyleSheet("font-size:18px; font-weight:600; padding:6px 4px;")
		s_layout.addWidget(title)

		# Nav buttons (order = sidebar order)
		self.btn_welcome   = NavButton("Welcome")
		self.btn_home      = NavButton("Home (Input)")
		self.btn_config    = NavButton("Configuration")
		self.btn_overview  = NavButton("System Overview")
		self.btn_bom       = NavButton("BOM")
		self.btn_schematic = NavButton("Schematics")

		# Add each button to the side bar layout 
		for b in (self.btn_welcome, self.btn_home, self.btn_config,
				  self.btn_overview, self.btn_bom, self.btn_schematic):
			s_layout.addWidget(b)

		s_layout.addStretch(1)  # add space below buttons so that the buttons are to top

		
		# ------------------------------------------------------------------------------------------
		# ------------------------------------------------------------------------------------------
		# Pages are created and placed in the QStackedWidget
		# ------------------------------------------------------------------------------------------
		# ------------------------------------------------------------------------------------------
		# ============ Main content (stack) ============
		"""
		- The QStackedWidget is crucial for creating multi-page user interfaces. 
		- It sets up a widget that allows the user to switch between different views,
		- After running this code, you can switch between pages using a commands like
			self.stack.setCurrentIndex(2): To show the 'config' page, which is at index 2 (0-indexed):
		"""
		self.stack = QStackedWidget()                           # Initialize the Stack
		self.pages = {                                          # Create a Dictionary of Pages
			"welcome":   WelcomePage(),
			"home"   :     HomePage(),
			"config":    ConfigPage(),
			"overview":  OverviewPage(),
			"bom":       BomPage(),
			"schematic": SchematicPage(),
		}


		# ---------------------------------------------------------------------------------------------
		# -- Signal Wirring --------------------------------------------------------------

		self.pages["home"].computeRequested.connect(self.on_compute_requested)          
		self.pages["config"].pduOverrideChanged.connect(self.on_pdu_override_changed)   
		self.pages["config"].nextClicked.connect(self._on_next_from_config)             
		self.pages["overview"].bomClicked.connect(self._on_bom_from_overview)



		#self.pages["home"].computeRequested.connect(lambda s, p: print("DEBUG computeRequested:", s, p)) #DEBUG


		# Instantiate each page once and keep references in a dict.
		self.stack.addWidget(self.pages["welcome"])         # Calls the addWidget() method of the QStackedWidget(self.stack) to place page objects into the stack container
		self.stack.addWidget(self.pages["home"])
		self.stack.addWidget(self.pages["config"])
		self.stack.addWidget(self.pages["overview"])
		self.stack.addWidget(self.pages["bom"])
		self.stack.addWidget(self.pages["schematic"])

		# ============ Wire up ============
		# When each button is clicked, call _show_page(index, button) to switch stack and update button states.
		self.btn_welcome.clicked.connect(lambda: self._show_page(0, self.btn_welcome))
		self.btn_home.clicked.connect(lambda: self._show_page(1, self.btn_home))
		self.btn_config.clicked.connect(self._on_config_from_sidebar)
		self.btn_overview.clicked.connect(self._on_overview_from_sidebar)
		self.btn_bom.clicked.connect(self._on_bom_from_overview)
		#self.btn_schematic.clicked.connect(lambda: self._show_page(5, self.btn_schematic))
		self.btn_schematic.clicked.connect(self._on_schematic_from_sidebar)


		# Default: welcome selected
		self.btn_welcome.setChecked(True)
		self.stack.setCurrentIndex(0)

		# ============ Assemble ============
		# Arranging the main components of the user interface. Place the navigation (the sidebar) next to the main viewing area (the self.stack).
		root_layout.addWidget(sidebar)              # Adds the sidebar widget to the main layout.
		root_layout.addWidget(self.stack, 1)        # Adds the QStackedWidget to the main layout and assigns a stretch factor of 1.
													# The self.stack (which holds all the different content pages) is the main content area. 
													# The stretch factor of 1  tells the layout to give all available extra space to the self.stack
													# making it expand and fill the window while keeping the sidebar its minimum size.
		self.setCentralWidget(root)                 # Sets the container widget (root) as the application's central content area.

		# --------------------------------
		#  --- Optional status bar ----
		# Add a status bar at the bottom and show initial text.
		status = QStatusBar()
		status.showMessage("Ready")
		self.setStatusBar(status)


		# Global surface style (move to theme/style.qss later if you want)
		# Sets the appearance of your application's widgets using Qt Style Sheets (QSS)
		# The method call self.setStyleSheet() is used to apply custom styling rules to the current widget (self) and all its child widgets.
		self.setStyleSheet("""                          
			QFrame#Sidebar {
				background: #ffffff;
				border: 1px solid #e9ecef;
				border-radius: 12px;
			}
			QWidget {
				background: #fafbfc;
				font-family: Segoe UI, Inter, Arial;
			}
		""")


	# --------------------------------------------------------------------------------
	# --- Page switching helper ----
	def _show_page(self, index: int, clicked_btn: QPushButton):                 # Private method to switch pages and update button states.
		# Update stack
		self.stack.setCurrentIndex(index)                                       # Show the page at index.
		# Update checked states
		for b in (self.btn_welcome, self.btn_home, self.btn_config,
				  self.btn_overview, self.btn_bom, self.btn_schematic):
			b.setChecked(b is clicked_btn)
		# Optional: update status text
		self.statusBar().showMessage(f"Showing: {clicked_btn.text()}")


	# ------------------------------------------------------------------------------------------
	# ------------------------------------------------------------------------------------------
	#                           Processing compute botton 
	# ------------------------------------------------------------------------------------------
	# ------------------------------------------------------------------------------------------
	"""
	on_compute_requested = “Go compute.”
	on_compute_finished = “We’re done computing—update everything.”


	* on_compute_requested 
	Triggered when HomePage emits computeRequested.
	Purpose: to start the computation workflow.
	Lives in MainWindow because it’s the orchestrator.

	What it does:
	Receives the user inputs (series & parallel).
	Calls the service → compute_system_overview({"series": s, "parallel": p}).
	Builds a payload dictionary that merges the results.
	Calls on_compute_finished(payload) once the computation succeeds.


	* on_compute_finished(payload: dict)
	riggered after computation completes successfully.
	Purpose: to handle results and update the UI/state.
	Also lives in MainWindow (so it can touch state + navigate).

	What it does:
	Validates the payload (check for errors).
	Saves data to self.state.last_inputs & self.state.last_results.
	Calls ConfigPage.load_from_state(state) to refresh that page.
	Switches to the Configuration page.
	Updates the status bar message.

	"""

	def on_compute_requested(self, s: int, p: int):
		
		# --- CLEAR ANY USER OVERRIDE BEFORE COMPUTE ---
		if hasattr(self.state, "set_pdu_override"):
			self.state.set_pdu_override(None)        # no recompute fn here; we're about to compute fresh
		else:
			self.state.user_pdu_override = None

		# Build a base payload with inputs
		payload = {"series": s, "parallel": p}

		try:
			# Call your facade/service (no UI code here)
			from .services.battery_service import compute_system_overview
			result = compute_system_overview({"series": s, "parallel": p})
			if isinstance(result, dict):
				payload.update(result)
		except Exception as e:
			payload["error"] = str(e)

		# Reuse existing flow (saves state, loads Config, navigates)
		self.on_compute_finished(payload)



	def on_compute_finished(self, payload: dict):
		if not isinstance(payload, dict):
			self.statusBar().showMessage("Compute failed: bad payload")
			return

		# If service reported an error, show and stop here.
		if payload.get("error"):
			self.statusBar().showMessage(f"Compute error: {payload['error']}")
			# optionally: stay on Home page and/or show a dialog
			return

		# Save inputs/results for other pages
		if "series" in payload and "parallel" in payload:
			self.state.last_inputs = {"series": payload["series"], "parallel": payload["parallel"]}
		self.state.last_results = payload
		self.state.last_results_raw = payload           # NEW: raw results for AppState
		self.state._rebuild_effective()                 # NEW: fills last_results_effective, including pdu_count


		# Prefill Configuration page (if it exposes a loader)
		cfg = self.pages.get("config")
		if hasattr(cfg, "load_from_state"):
			try:
				cfg.load_from_state(self.state)
			except Exception:
				# don't crash UI if the page can't load yet
				pass


		print("MAIN got payload:", payload)

		# Navigate to Configuration page (index 2)
		self._show_page(2, self.btn_config)
		self.statusBar().showMessage("Inputs computed — Configuration ready")


	def on_pdu_override_changed(self, count: int):
		# What the service auto-computed last time
		computed = (self.state.last_results or {}).get("pdu_count")

		if computed in (1, 2) and count == computed:
			# Same as auto → treat as "no override"
			self.state.set_pdu_override(None, recompute_fn=self._recompute_effective)
		else:
			# Different from auto → real user override
			self.state.set_pdu_override(count, recompute_fn=self._recompute_effective)

		# Recompute effective values in state (pdu_count, status, etc.)
		self._recompute_effective()

		# ---- Refresh Configuration page ----
		cfg = self.pages.get("config")
		if cfg and hasattr(cfg, "load_from_state"):
			cfg.load_from_state(self.state)

		# ---- Refresh Overview page ----
		ov = self.pages.get("overview")
		if ov and hasattr(ov, "load_from_state"):
			ov.load_from_state(self.state)



	def _on_next_from_config(self):
		
		cfg_page = self.pages.get("config")
		if cfg_page is not None:
			# 1) Read the three checkboxes from the Config page
			heater      = cfg_page.chk_heater.isChecked()
			ext_series  = cfg_page.chk_ext_series.isChecked()
			ext_molex   = cfg_page.chk_ext_molex.isChecked()

			# 2) Keep a copy inside last_inputs (so backend/BOM can use it)
			inputs = getattr(self.state, "last_inputs", {}) or {}
			inputs["heater"]     = heater
			inputs["ext_series"] = ext_series
			inputs["ext_molex"]  = ext_molex
			self.state.last_inputs = inputs

			# 3) Convenience fields on the state object
			self.state.heater_enabled = heater
			self.state.extensions = {
				"series": ext_series,
				"molex_signal_ext": ext_molex,
			}


		# (optional) prefill Overview from current state
		ov = self.pages.get("overview")
		if hasattr(ov, "load_from_state"):
			try:
				ov.load_from_state(self.state)
			except Exception:
				pass

		# switch page (index must match your addWidget order)
		self._show_page(3, self.btn_overview)
		self.statusBar().showMessage("Opened System Overview")


	
	def _on_bom_from_overview(self):
		# Optionally prefill BOM page from current state
		bom = self.pages.get("bom")
		if hasattr(bom, "load_from_state"):
			try:
				bom.load_from_state(self.state)
			except Exception:
				pass

		# switch page (index 4 is BOM in your stack)
		self._show_page(4, self.btn_bom)
		self.statusBar().showMessage("Opened BOM")




	def _recompute_effective(self) -> int:
		"""
		Decide which PDU count is in effect right now:
		- If the user set an override (1/2), prefer it.
		- Else fall back to the computed result from the last run.
		- Guard to a sane default (1) if missing/invalid.
		Also reflects the choice back into the Config page radios WITHOUT emitting signals.
		"""
		results  = getattr(self.state, "last_results", {}) or {}
		computed = results.get("pdu_count")           # may be None/1/2
		override = getattr(self.state, "user_pdu_override", None)  # None/1/2

		effective = override if override in (1, 2) else computed
		if effective not in (1, 2):
			effective = 1

		# Reflect selection in the UI (quietly — no signals)
		try:
			self.pages["config"]._set_pdu_selector(int(effective))
		except Exception:
			pass

		return int(effective)

	# -----------------------------
	# OPTIONAL: Re-run your service with the effective override
	def _apply_pdu_override_to_results(self, effective: int) -> None:
		"""
		If your pack sizing / headroom / status depend on PDU count,
		re-run the computation here and refresh labels.
		Wire this to your real service call.
		"""
		try:
			# Example wiring — adapt to your actual API
			inputs = getattr(self.state, "last_inputs", {}) or {}
			s = inputs.get("series")
			p = inputs.get("parallel")

			if s and p:
				# Suppose compute_pack can take a user override:
				# new_results = compute_pack(s, p, pdu_override=effective)
				# If not, write a thin wrapper that forces PDU and recalculates status/headroom.
				new_results = dict(getattr(self.state, "last_results", {}))
				new_results["pdu_count"] = int(effective)
				# TODO: recompute any dependent fields here:
				# new_results["status"] = recalc_status(...)

				self.state.last_results = new_results

				# Refresh Config page labels
				cfg = self.pages["config"]
				cfg.update_pdu_display(new_results.get("pdu_count"), new_results.get("status"))
				# If Result page mirrors it, update there too (if you have such a method)
				if "result" in self.pages and hasattr(self.pages["result"], "load_from_state"):
					self.pages["result"].load_from_state(self.state)

		except Exception as ex:
			print(f"[apply_pdu_override_to_results] {ex!r}")

	def _recompute_effective(self) -> int:
		results  = getattr(self.state, "last_results", {}) or {}
		computed = results.get("pdu_count")
		override = getattr(self.state, "user_pdu_override", None)

		effective = override if override in (1, 2) else computed
		if effective not in (1, 2):
			effective = 1

		# reflect in UI without emitting
		try:
			self.pages["config"]._set_pdu_selector(int(effective))
		except Exception:
			pass

		return int(effective)



	def _on_config_from_sidebar(self):
	    cfg = self.pages.get("config")
	    if hasattr(cfg, "load_from_state"):
	        try:
	            cfg.load_from_state(self.state)
	        except:
	            pass

	    self._show_page(2, self.btn_config)


	def _on_overview_from_sidebar(self):
	    ov = self.pages.get("overview")
	    if hasattr(ov, "load_from_state"):
	        try:
	            ov.load_from_state(self.state)
	        except:
	            pass

	    self._show_page(3, self.btn_overview)

	def _on_schematic_from_sidebar(self):
	    schem = self.pages.get("schematic")
	    if hasattr(schem, "load_from_state"):
	        try:
	            schem.load_from_state(self.state)
	        except Exception as e:
	            print("schematic load failed:", e)

	    self._show_page(5, self.btn_schematic)





