from PySide6.QtWidgets import (
	QWidget, QVBoxLayout, QLabel, QGroupBox, QRadioButton, QButtonGroup, QHBoxLayout, QPushButton, QCheckBox, QMessageBox
)
from PySide6.QtCore import Qt,  Signal


#QWidget: The base class for all visual elements (windows, buttons, labels, etc.)
#QVBoxLayout: A layout manager that arranges widgets vertically (top to bottom).
#QLabel: A simple widget for displaying text or images.
#Qt: Contains constants like AlignCenter and RichText for alignment and display options.

HEATER_MAX_PARALLEL = 6 

class ConfigPage(QWidget):
	
	pduOverrideChanged = Signal(int)			# declaring a new type of message that this widget can send
	nextClicked = Signal()   					# emitted when user presses "Next"
	heaterChanged = Signal(bool)
	seriesExtChanged = Signal(bool)
	molexExtChanged = Signal(bool)


	def __init__(self):
		super().__init__()

		# Creates a vertical layout manager for this page.
		layout = QVBoxLayout(self)					
		layout.setContentsMargins(24, 24, 24, 24)


		# -- define lbl_title -- 
		lbl_title = QLabel("System Configuration Page")
		lbl_title.setAlignment(Qt.AlignCenter)
		lbl_title.setStyleSheet("font-size: 22px; font-weight: 600;")
		layout.addWidget(lbl_title)


		# -- define sp label -- 
		self.lbl_config = QLabel("Configuration: —")
		self.lbl_config.setAlignment(Qt.AlignCenter)
		self.lbl_config.setStyleSheet("""
			font-size: 18px;
			color: #555;
		""")
		layout.addWidget(self.lbl_config)

		
		# -------------------------------------------------------------------------------
		# PDU selecter
		# guard to prevent re-emitting while we change selection programmatically
		self._syncing = False

		# --- PDU selector UI (two radios) ---
		box = QGroupBox("PDU Selection")
		box_v = QVBoxLayout(box) 			# vertical layout for the box
		rad_row = QHBoxLayout() 			# # Row for radios
		self.rb_pdu1 = QRadioButton("1 PDU")
		self.rb_pdu2 = QRadioButton("2 PDUs")

		rad_row.addWidget(self.rb_pdu1)
		rad_row.addWidget(self.rb_pdu2)
		rad_row.addStretch(1)


		# ⬅️ IMPORTANT: actually add the row into the box
		box_v.addLayout(rad_row)

		# Note INSIDE the same box (only create it once)
		self.lbl_note = QLabel("")
		self.lbl_note.setWordWrap(True)
		self.lbl_note.setStyleSheet("""
			font-size: 15px;
			color: #444;
			margin-top: 6px;
			line-height: 1.3;
		""")
		box_v.addWidget(self.lbl_note)

		# add the whole selector box to your page layout
		layout.addWidget(box)

		# make them mutually exclusive and give them numeric IDs
		self.pdu_group = QButtonGroup(self)
		self.pdu_group.addButton(self.rb_pdu1, 1)
		self.pdu_group.addButton(self.rb_pdu2, 2)

		# Every time any radio in the QButtonGroup toggles (on/off), Qt calls _on_pdu_radio_toggled(id, checked).
		self.pdu_group.idToggled.connect(self._on_pdu_radio_toggled)		# self.pdu_group: a special Qt object that groups buttons together Its job: 
																			# makes the buttons mutually exclusiv and emits signals when state changes

																			# .idToggled Built in signal automatically emits 2 pieces of info every time any button changes:
																			# idToggled(int id, bool checked): id is the numeric ID you gave to the button (1 or 2) 
																			# and checked is a boolean (True if it was just selected, False if it was deselected)

																			# .connect(self._on_pdu_radio_toggled): connects that signal to your own custom function (slot)

		

		# syncing to avoidsending PDU ovewrite signal by setting self.syncing to true 
		# if self.syncing = false Qt automatically emits a signal — toggled(True) 
		# or idToggled(id, True) =  emit your pduOverrideChanged signal unintentionally.
		# this means before the user even touches the UI, your app might think “the user changed the PDU to 1”.
		self._syncing = True				#Turn on “quiet mode
		self.rb_pdu1.setChecked(True)		#Programmatically check the first radio button (“1 PDU”)
		self._syncing = False				#Turn off quiet mode


		# ---------------------------------------------------------
		# Heater box
		heater_box = QGroupBox("Heater")
		heater_layout = QVBoxLayout(heater_box)
		self.lbl_heater_warn = QLabel(
			f"⚠ Heater option is only available up to {HEATER_MAX_PARALLEL}P. "
			"Reduce Parallel count to enable heater."
		)
		self.lbl_heater_warn.setWordWrap(True)
		self.lbl_heater_warn.setStyleSheet(
			"color: #b00020; font-size: 13px; margin-left: 4px; margin-top: 4px;"
		)
		self.lbl_heater_warn.hide()
		heater_layout.addWidget(self.lbl_heater_warn)
		self.chk_heater = QCheckBox("Enable heater")
		heater_layout.addWidget(self.chk_heater)
		layout.addWidget(heater_box)
		self._heater_sync = False
		self.chk_heater.toggled.connect(self._on_heater_toggled)


		# ---------------------------------------------------------
		#  Extensions box
		ext_box = QGroupBox("Extensions")
		ext_layout = QVBoxLayout(ext_box)

		self.chk_ext_series = QCheckBox(
			"Are battery modules spaced far apart? (use longer series cables 280mm --> 1000mm)"
		)
		self.chk_ext_molex = QCheckBox(
		"""
		Is the PDU far from the system? (add molex signal cables for extension)

		
		Note: this is to be removed as there is no molex signal extension cable.
		This will be changed to power cable output 600mm → 1500mm
		This entire extension section is to be added as a dropdown menu in BOM page
		"""
		)


		ext_layout.addWidget(self.chk_ext_series)
		ext_layout.addWidget(self.chk_ext_molex)
		layout.addWidget(ext_box)

 
		# --- Next button ---
		self.btn_next = QPushButton("Next → System Overview")
		self.btn_next.setFixedHeight(36)
		self.btn_next.setCursor(Qt.PointingHandCursor)
		self.btn_next.setStyleSheet("""
			font-size: 16px;
			font-weight: 600;
			color: white;
			background-color: #0078D7;
			border: none;
			border-radius: 6px;
			padding: 6px 12px;
		""")
		layout.addWidget(self.btn_next, alignment=Qt.AlignRight)

		# connect to signal
		self.btn_next.clicked.connect(self.nextClicked.emit)


	"""
	# -------------------------------------------------------------------------------------------
	# -- This is a utility function for updating the text of the PDU label --
	def update_pdu_display(self, pdu_count=None, status=None):
		# Prepare text lines
		line1 = f"PDUs: {pdu_count if pdu_count is not None else '—'}"
		# show a second line only if status is provided
		line2 = f"<br>Status: {status}" if status not in (None, "") else ""
		# Set HTML text with a line break
		html = f"{line1}{line2}"				
		self.lbl_pdu.setText(html)
		self.lbl_pdu.setTextFormat(Qt.RichText)
	"""


	# -------------------------------------------------------------------------------------------
	# -- This is called by the MainWindow (after pressing Compute) --
	# -- It receives the global AppState object that holds the results from the service calculations.
	def load_from_state(self, state):
		try:
			# --- show S/P configuration ---
			inputs = getattr(state, "last_inputs", {}) or {}
			s = inputs.get("series")
			p = inputs.get("parallel")
			self.lbl_config.setText(f"Configuration: {s}s {p}p" if s and p else "Configuration: —")

			# --- show PDU results (use EFFECTIVE: override -> else computed, default 1) ---
			results  = getattr(state, "last_results", {}) or {}
			status   = results.get("status")
			override = getattr(state, "user_pdu_override", None)   # None or 1/2
			computed = results.get("pdu_count")                    # 1/2 from service

			effective = override if override in (1, 2) else computed
			if effective not in (1, 2):
				effective = 1
			effective = int(effective)

			#  restore checkboxes from inputs
			self.chk_heater.setChecked(bool(inputs.get("heater", False)))
			self._current_parallel = p
			self._apply_heater_constraint(show_dialog=False)
			self.chk_ext_series.setChecked(bool(inputs.get("ext_series", False)))
			self.chk_ext_molex.setChecked(bool(inputs.get("ext_molex", False)))

			# reflect in radios quietly and update label
			self._set_pdu_selector(effective)
			#self.update_pdu_display(effective, status)

			#  update the note here
			self.lbl_note.setText(self._compute_pdu_note(state))


		except Exception as e:
			print("[ConfigPage.load_from_state] error:", e)
			self.update_pdu_display()
			self.lbl_config.setText("Configuration: —")



	# -------------------------------------------------------------------------------------------
	# Method that sends PDU overwite signal 
	# if you set _syncing = True, that method runs, but immediately returns early before reaching .emit()
	def _on_pdu_radio_toggled(self, id: int, checked: bool):
		if not checked:           # we only care when a button becomes checked
			return
		if self._syncing:         # ignore changes we made programmatically
			return
		# user actually changed it → tell the app
		self.pduOverrideChanged.emit(id)   # id is 1 or 2


	def _set_pdu_selector(self, count: int):
		"""Set which PDU radio is checked (1 or 2), without triggering signals."""
		try:
			self._syncing = True
			self.rb_pdu1.setChecked(count == 1)
			self.rb_pdu2.setChecked(count == 2)
		finally:
			self._syncing = False

	def _compute_pdu_note(self, state) -> str:
		raw      = getattr(state, "last_results", {}) or {}
		computed = raw.get("pdu_count")                  # 1/2 or None
		override = getattr(state, "user_pdu_override", None)  # None/1/2

		if override is None:
			return "System auto-selected."
		if computed in (1, 2) and override == computed:
			return "System auto-selected (matches your choice)."
		if override == 1 and (computed and computed > 1):
			return "Continuous current limited to 350 A (per user PDU selection)."
		if override == 2 and computed == 1:
			return "Redundancy in PDU per user request."
		return "PDU selection set by user."




	def _heater_allowed(self) -> bool:
		try:
			p = self._current_parallel
			if p is None:
				return True
			return int(p) <= int(HEATER_MAX_PARALLEL)
		except Exception:
			return True

	def _apply_heater_constraint(self, *, show_dialog: bool) -> None:
		allowed = self._heater_allowed()

		if allowed:
			self.lbl_heater_warn.hide()
			self.chk_heater.setEnabled(True)
			return

		# Not allowed
		self.lbl_heater_warn.show()
		self.chk_heater.setEnabled(False)

		# Force-off if it was enabled
		if self.chk_heater.isChecked():
			try:
				self._heater_sync = True
				self.chk_heater.setChecked(False)
			finally:
				self._heater_sync = False

		if show_dialog:
			p = self._current_parallel
			QMessageBox.warning(
				self,
				"Heater not available",
				f"Heater option is only supported up to {HEATER_MAX_PARALLEL}P.\n\n"
				f"Current configuration: {p}P.\n"
				"Reduce Parallel count to enable heater."
			)

	def _on_heater_toggled(self, checked: bool) -> None:
		if self._heater_sync:
			return
		if checked and (not self._heater_allowed()):
			self._apply_heater_constraint(show_dialog=True)
			return
