"""
Home (Input) page:
  - Two input modes: By Configuration (S/P) or By Voltage & Capacity (V/Ah)
  - Keeps both representations in sync
  - Validates ranges
  - On Continue, emits a signal with (series, parallel) and *optionally*
	calls a service if present to pre-Continue results
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
	QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
	QSpinBox, QComboBox, QRadioButton, QButtonGroup, QPushButton,
	QMessageBox
)
from src.services.battery_service import compute_system_overview


# ---- domain constants  ----
from app.battery_specs import V_NOM, CAPACITY_AH  # nominal cell voltage, cell capacity

MIN_SERIES = 2
MAX_SERIES = 17
MIN_PARALLEL = 1
MAX_PARALLEL = 8
MAX_TOTAL_BATTERIES = 32
TOL = 1e-6  # float tolerance for exact mapping checks



class HomePage(QWidget):

	
	# Signal 
	# In Qt (and PySide6), a signal is a built-in messaging system.
	computeRequested = Signal(int, int) # This defines a new signal that can emit two integer values.
										# those integers represent the series (S) and parallel (P) values.
										# use this one before running any heavy calculation 
										# for example, when the user clicks Compute, and you just want to tell the app:
										# the user entered S=4, P=6 — go compute something or prepare the next step.
	computeFinished = Signal(dict) 		# if you wire a service, emit results for Overview
										# This defines a signal that emits a dictionary (dict).
										# The dictionary can contain any structured data

	def __init__(self):
		super().__init__()



		self._syncing = False
		self.setObjectName("HomeInputPage")

		# ---------- page layout ----------
		root = QVBoxLayout(self)
		root.setContentsMargins(24, 24, 24, 24)
		root.setSpacing(16)

		title = QLabel("Home (Input)")
		title.setStyleSheet("font-size: 20px; font-weight: 600;")
		root.addWidget(title)

		# ---------- mode selector ----------
		mode_box = QGroupBox("Input Mode")
		mode_layout = QHBoxLayout(mode_box)

		self.rb_config = QRadioButton("By Configuration (S / P)")
		self.rb_vc = QRadioButton("By Voltage & Capacity")
		self.rb_config.setChecked(True)

		self.mode_group = QButtonGroup(self)
		self.mode_group.addButton(self.rb_config, 0)
		self.mode_group.addButton(self.rb_vc, 1)

		mode_layout.addWidget(self.rb_config)
		mode_layout.addWidget(self.rb_vc)
		mode_layout.addStretch(1)
		root.addWidget(mode_box)

		# ---------- By Configuration (S/P) ----------
		self.box_sp = QGroupBox("Configuration (S / P)")
		sp_layout = QHBoxLayout(self.box_sp)

		self.spin_series = QSpinBox()
		self.spin_series.setRange(MIN_SERIES, MAX_SERIES)
		self.spin_series.setValue(3)

		self.spin_parallel = QSpinBox()
		self.spin_parallel.setRange(MIN_PARALLEL, MAX_PARALLEL)
		self.spin_parallel.setValue(5)

		sp_layout.addWidget(QLabel("Series (S):"))
		sp_layout.addWidget(self.spin_series)
		sp_layout.addSpacing(12)
		sp_layout.addWidget(QLabel("Parallel (P):"))
		sp_layout.addWidget(self.spin_parallel)
		sp_layout.addStretch(1)
		root.addWidget(self.box_sp)

		# ---------- By Voltage & Capacity ----------
		self.box_vc = QGroupBox("Voltage & Capacity (derived options)")
		vc_layout = QHBoxLayout(self.box_vc)

		# precompute discrete options based on ranges and cell specs
		self.voltage_options = [round(s * V_NOM, 1) for s in range(MIN_SERIES, MAX_SERIES + 1)]
		self.capacity_options = [i * CAPACITY_AH for i in range(MIN_PARALLEL, MAX_PARALLEL + 1)]

		self.cb_voltage = QComboBox()
		for v in self.voltage_options:
			self.cb_voltage.addItem(str(v))
		self.cb_voltage.setCurrentIndex(1)  # aligns with S=3 example

		self.cb_capacity = QComboBox()
		for ah in self.capacity_options:
			self.cb_capacity.addItem(str(ah))
		self.cb_capacity.setCurrentIndex(1)  # aligns with P=2 example

		vc_layout.addWidget(QLabel("Voltage (nominal):"))
		vc_layout.addWidget(self.cb_voltage)
		vc_layout.addSpacing(12)
		vc_layout.addWidget(QLabel("Capacity (Ah):"))
		vc_layout.addWidget(self.cb_capacity)
		vc_layout.addStretch(1)
		root.addWidget(self.box_vc)

		# ---------- actions ----------
		self.btn_compute = QPushButton("Compute")
		self.btn_compute.setCursor(Qt.PointingHandCursor)
		self.btn_compute.setFixedHeight(36)
		root.addSpacing(8)
		root.addWidget(self.btn_compute, alignment=Qt.AlignLeft)

		root.addStretch(1)

		# initial state: show S/P, disable V/Ah
		self._apply_mode_ui(is_config=True)
		self._sync_from_sp()  # initialize V/Ah from default S/P

		# ---------- wiring ----------
		self.mode_group.idToggled.connect(self._on_mode_change)
		self.spin_series.valueChanged.connect(self._sync_from_sp)
		self.spin_parallel.valueChanged.connect(self._sync_from_sp)
		self.cb_voltage.currentTextChanged.connect(self._sync_from_vc)
		self.cb_capacity.currentTextChanged.connect(self._sync_from_vc)
		self.btn_compute.clicked.connect(self._on_compute_clicked)

		# re-entrancy guard (prevents recursive updates when syncing)
		self._syncing = False

	# ---------------- helpers (UI logic) ----------------

	def _on_mode_change(self, _id: int, checked: bool):
		if not checked:
			return
		is_config = (_id == 0)
		self._apply_mode_ui(is_config)
		# keep both views consistent when switching
		if is_config:
			self._sync_from_sp()
		else:
			self._sync_from_vc()

	def _apply_mode_ui(self, is_config: bool):
		self.box_sp.setEnabled(is_config)
		self.box_vc.setEnabled(not is_config)

	def _sync_from_sp(self):
		if self._syncing:
			return
		s = self.spin_series.value()
		p = self.spin_parallel.value()
		# simple range guard (widgets already enforce, but be defensive)
		if not (MIN_SERIES <= s <= MAX_SERIES and MIN_PARALLEL <= p <= MAX_PARALLEL):
			return
		v = round(s * V_NOM, 1)
		ah = p * CAPACITY_AH
		try:
			self._syncing = True
			# update combos to reflect current S/P
			self._set_combo_to_value(self.cb_voltage, v)
			self._set_combo_to_value(self.cb_capacity, ah)
		finally:
			self._syncing = False

	def _sync_from_vc(self):
		if self._syncing:
			return
		v_txt = self.cb_voltage.currentText().strip()
		ah_txt = self.cb_capacity.currentText().strip()
		if not v_txt or not ah_txt:
			return
		v = float(v_txt)
		ah = float(ah_txt)
		# derive s and p, check “exact” mapping to discrete options
		s_f = v / V_NOM
		p_f = ah / CAPACITY_AH
		s = int(round(s_f))
		p = int(round(p_f))
		if not (MIN_SERIES <= s <= MAX_SERIES and MIN_PARALLEL <= p <= MAX_PARALLEL):
			return
		if abs(s_f - s) < TOL and abs(p_f - p) < TOL:
			try:
				self._syncing = True
				self.spin_series.setValue(s)
				self.spin_parallel.setValue(p)
			finally:
				self._syncing = False

	@staticmethod
	def _set_combo_to_value(combo: QComboBox, value):
		# selects the item with matching text if present
		idx = combo.findText(str(value))
		if idx >= 0:
			combo.setCurrentIndex(idx)

	# ---------------- Method that runs when user press compute ----------------
	# figure out what the user enteredand  = Reads S/P (series/parallel) from the UI
	# resolve to S/P regardless of current mode
	#  emits computeRequested.emit(s, p)
	def _on_compute_clicked(self):


		#check which mode the user entered 
		# If the “By Configuration (S/P)” radio button is active → read the two spin boxes directly:
		if self.rb_config.isChecked():
			s = self.spin_series.value()
			p = self.spin_parallel.value()
		else:  												#If  “By Voltage & Capacity” mode → read those combo boxes instead.
			# derive from V/Ah and validate exact mapping
			v = float(self.cb_voltage.currentText())
			ah = float(self.cb_capacity.currentText())
			s_f = v / V_NOM									#Convert voltage and capacity back into their S & P 
			p_f = ah / CAPACITY_AH
			s = int(round(s_f))
			p = int(round(p_f))


		"""
		#Validates that the selected voltage and capacity are exactly valid combinations of S/P (within tolerance).
		# For example, if a voltage doesn’t divide evenly by the cell voltage, it’s not a real configuration.
		#Shows a warning message box if the numbers don’t map correctly and stops (return).
		if not (abs(s_f - s) < TOL and abs(p_f - p) < TOL):
			QMessageBox.warning(self, "Invalid Selection",
								"Selected Voltage & Capacity do not map to a supported S/P configuration.")
			return
		"""

		"""
		# final range guard. Makes sure S and P are within the allowed range
		if not (MIN_SERIES <= s <= MAX_SERIES and MIN_PARALLEL <= p <= MAX_PARALLEL):
			QMessageBox.warning(self, "Out of Range",
								f"Series must be {MIN_SERIES}–{MAX_SERIES} and Parallel must be {MIN_PARALLEL}–{MAX_PARALLEL}.")
			return
		"""

		# notify listeners (e.g., MainWindow) if you want to navigate
		# ---- total battery count constraint ----
		if s * p > MAX_TOTAL_BATTERIES:
			max_p = MAX_TOTAL_BATTERIES // s
			QMessageBox.warning(
				self,
				"Invalid configuration",
				f"Total batteries limited to {MAX_TOTAL_BATTERIES}.\n\n"
				f"For {s}S, maximum allowed Parallel is {max_p}P."
			)
			return

		self.computeRequested.emit(s, p)			#Emits a signal: “The user requested a compute using these S/P values.”

		

		