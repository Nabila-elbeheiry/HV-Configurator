from PySide6.QtWidgets import QWidget,  QGroupBox, QVBoxLayout, QLabel, QPushButton , QHBoxLayout
from PySide6.QtCore import Qt, Signal



class OverviewPage(QWidget):
	
	bomClicked = Signal()

	def __init__(self):
		super().__init__()
		layout = QVBoxLayout(self)
		layout.setContentsMargins(24, 24, 24, 24)

		lbl = QLabel("System Overview Page")
		lbl.setAlignment(Qt.AlignCenter)
		lbl.setStyleSheet("font-size: 22px; font-weight: 600;")
		layout.addWidget(lbl)


			# --- System Configuration box ---
		box = QGroupBox("System Configuration")
		box_layout = QVBoxLayout(box)

		# Row 1: configuration text
		self.lbl_cfg = QLabel("Configuration: —")
		self.lbl_cfg.setStyleSheet("font-size:16px; font-weight:600;")
		box_layout.addWidget(self.lbl_cfg)

		# Row 2: PDUs + note on the same line
		row_pdus = QHBoxLayout()

		self.lbl_pdus = QLabel("PDUs: —")
		self.lbl_pdus.setStyleSheet("font-size:16px; font-weight:600;")

		self.lbl_note = QLabel("")   # inline note
		self.lbl_note.setWordWrap(True)
		self.lbl_note.setStyleSheet("font-size:14px; color:#555; margin-left:12px;")

		row_pdus.addWidget(self.lbl_pdus)
		row_pdus.addWidget(self.lbl_note)
		row_pdus.addStretch(1)       # push everything to the left

		box_layout.addLayout(row_pdus)

		# Row 3: heater status (separate row)
		self.lbl_heater = QLabel("Heater: —")
		self.lbl_heater.setStyleSheet("font-size:14px; color:#333; margin-top:6px;")
		box_layout.addWidget(self.lbl_heater)

		# Add box to page layout
		layout.addWidget(box)


		# -----------------------------------------------------------------
		# --- Electrical Specs box ---
		specs = QGroupBox("Electrical Specs")
		specs_layout = QVBoxLayout(specs)

		# rows (labels you will fill in load_from_state)
		self.row_v_nom  = QLabel("Nominal Voltage: —")
		self.row_v_max  = QLabel("Max Voltage: —")
		self.row_i_cont = QLabel("Continuous Current: —")
		self.row_i_peak = QLabel("Peak Current: —")
		self.row_p_cont = QLabel("Continuous Power: —")
		self.row_p_peak = QLabel("Peak Power: —")
		self.row_cap    = QLabel("Capacity: —")
		self.row_energy = QLabel("Energy: —")

		for w in (
			self.row_v_nom, self.row_v_max,
			self.row_i_cont, self.row_i_peak,
			self.row_p_cont, self.row_p_peak,
			self.row_cap, self.row_energy
		):
			w.setStyleSheet("font-size:15px;")
			specs_layout.addWidget(w)

		layout.addWidget(specs)

		 # --- Go to BOM button (bottom right) ---
		self.btn_bom = QPushButton("Continue to BOM")
		self.btn_bom.setFixedHeight(36)
		self.btn_bom.setCursor(Qt.PointingHandCursor)
		self.btn_bom.setStyleSheet("""
			font-size: 16px;
			font-weight: 600;
			color: white;
			background-color: #0078D7;
			border: none;
			border-radius: 6px;
			padding: 6px 12px;
		""")
		layout.addWidget(self.btn_bom, alignment=Qt.AlignRight)

		# when clicked, emit our custom signal
		self.btn_bom.clicked.connect(self.bomClicked.emit)


		 
	def _fmt(self, val, unit):
		# show "—" for None/empty; otherwise format with unit
		if val in (None, "", "—"):
			return "—"
		try:
			# nice rounding for floats
			if isinstance(val, float):
				# keep sensible digits
				val = round(val, 2) if abs(val) < 100 else round(val, 1)
		except Exception:
			pass
		return f"{val} {unit}"

	def _get(self, d, key, default=None):
		return (d or {}).get(key, default)

	def load_from_state(self, state):
		"""
		Populate Overview > System Configuration from AppState.
		- Shows S/P
		- Shows PDUs (effective: override if set, else computed)
		- Shows a note per your rules
		"""
		try:
			inputs  = getattr(state, "last_inputs", {}) or {}
			results = getattr(state, "last_results", {}) or {}

			s = inputs.get("series")
			p = inputs.get("parallel")
			cfg_txt = f"{s}s {p}p" if s and p else "—"
			self.lbl_cfg.setText(f"Configuration: {cfg_txt}")

			computed = results.get("pdu_count")   # auto-picked by service
			override = getattr(state, "user_pdu_override", None)  # None or 1/2

			# effective PDUs (what the app should use everywhere)
			effective = override if override in (1, 2) else computed
			if effective not in (1, 2):
				effective = 1  # safe default

			self.lbl_pdus.setText(f"PDUs: {effective}")


			# --- Note logic you requested ---
			raw      = getattr(state, "last_results", {}) or {}
			computed = raw.get("pdu_count")
			override = getattr(state, "user_pdu_override", None)
			effective = override if override in (1, 2) else computed

			# Build the note:
			if override is None:
				note = "System auto-selected."
			elif computed in (1, 2) and override == computed:
				note = "System auto-selected (matches your choice)."
			elif override == 1 and computed and computed > 1:
				note = "Continuous current limited to 300 A (per user PDU selection)."
			elif override == 2 and computed == 1:
				note = "Redundancy in PDU per user request."
			else:
				note = "PDU selection set by user."

			self.lbl_note.setText(note)
			heater_flag = getattr(state, "heater_enabled", False)
			self.lbl_heater.setText(f"Heater: {'Enabled' if heater_flag else 'Disabled'}")

			# ---- Electrical Specs ----
			r = getattr(state, "last_results", {}) or {}

			v_nom  = self._get(r, "voltage_nominal")
			v_max  = self._get(r, "voltage_max")
			i_cont = self._get(r, "cont_current_a")
			i_peak = self._get(r, "peak_current_a")
			p_cont = self._get(r, "cont_power_kw_nom") or self._get(r, "cont_power_kw")
			p_peak = self._get(r, "peak_power_kw")
			cap    = self._get(r, "capacity_ah")
			energy = self._get(r, "energy_kwh")




			# --- PDU logic for capping continuous current when forcing 1 PDU ---
			computed_pdu = r.get("pdu_count")                     # 1 or 2
			override     = getattr(state, "user_pdu_override", None)  # None/1/2
			per_pdu_lim  = self._get(r, "per_pdu_limit_A", 350)   # default 350 A if not provided

			# Effective PDU (what the UI uses everywhere)
			effective_pdu = override if override in (1, 2) else computed_pdu

			# If service computed 2 PDUs but user forced 1 → cap display at per-PDU limit
			if override == 1 and computed_pdu == 2 and i_cont not in (None, "—"):
				i_cont_disp = min(i_cont, per_pdu_lim)
				i_cont_suffix = f" (limited to {per_pdu_lim} A due to 1 PDU override)"
			else:
				i_cont_disp = i_cont
				i_cont_suffix = ""


			# Paint rows
			self.row_v_nom.setText( f"Nominal Voltage: {self._fmt(v_nom, 'V')}" )
			self.row_v_max.setText( f"Max Voltage: {self._fmt(v_max, 'V')}" )
			self.row_i_cont.setText(f"Continuous Current: {self._fmt(i_cont_disp, 'A')}")
			self.row_i_peak.setText(f"Peak Current: {self._fmt(i_peak, 'A')}")
			self.row_p_cont.setText(f"Continuous Power: {self._fmt(p_cont, 'kW')}")
			self.row_p_peak.setText(f"Peak Power: {self._fmt(p_peak, 'kW')}")
			self.row_cap.setText(   f"Capacity: {self._fmt(cap, 'Ah')}")
			self.row_energy.setText(f"Energy: {self._fmt(energy, 'kWh')}")


		except Exception:
			self.lbl_cfg.setText("Configuration: —")
			self.lbl_pdus.setText("PDUs: —")
			self.lbl_note.setText("")
