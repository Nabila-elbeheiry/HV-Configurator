from PySide6.QtCore import Qt
#from .services.bom_service import compute_bom
from app.bom_calculator import build_bom_from_state
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QFileDialog
)


class BomPage(QWidget):
	"""
	Shows a Bill of Materials table driven from AppState.last_results["bom"].
	Expect bom to be a list of dicts like:
		{"ref": "B1", "qty": 2, "part": "Cell 52Ah", "notes": "..."}
	Adjust field names below to match your real data.
	"""

	def __init__(self):
		super().__init__()

		layout = QVBoxLayout(self)
		layout.setContentsMargins(24, 24, 24, 24)

		# Title
		#lbl_title = QLabel("Bill of Materials (BOM)")
		#lbl_title.setAlignment(Qt.AlignCenter)
		#lbl_title.setStyleSheet("font-size: 22px; font-weight: 600;")
		#layout.addWidget(lbl_title)


		# ---- Header labels ----
		self.lbl_title = QLabel("Bill of Materials (BOM)")
		self.lbl_title.setAlignment(Qt.AlignCenter)
		self.lbl_title.setStyleSheet("font-size: 18px; font-weight: 600;")

		self.lbl_config = QLabel("")   # will be filled by load_from_state
		self.lbl_config.setAlignment(Qt.AlignCenter)
		self.lbl_config.setStyleSheet("font-size: 12px;")

		layout.addWidget(self.lbl_title)
		layout.addWidget(self.lbl_config)

		# Table
		self.table = QTableWidget(0, 8, self)
		self.table.setHorizontalHeaderLabels(
			[
				"Item",
				"Part Number",
				"Description",
				"Quantity",
				"Units",
				"Unit Price",
				"Line Total",
				"Notes",
			]
		)
		self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
		self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
		self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
		self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)

		self.table.setAlternatingRowColors(True)
		self.table.setEditTriggers(QTableWidget.NoEditTriggers)
		self.table.setSelectionBehavior(QTableWidget.SelectRows)

		layout.addWidget(self.table)


		# -----------------------------------------
		# Export button
		self.btn_export = QPushButton("Export to Excel")
		self.btn_export.setFixedWidth(180)
		self.btn_export.setStyleSheet("""
			QPushButton {
				background-color: #0078d4;
				color: white;
				padding: 8px 16px;
				border-radius: 6px;
				font-size: 14px;
				font-weight: 500;
			}
			QPushButton:hover {
				background-color: #1690ff;
			}
			QPushButton:pressed {
				background-color: #005a9e;
			}
		""")
		self.btn_export.clicked.connect(self._on_export_clicked)

		# Make button centered
		btn_layout = QHBoxLayout()
		btn_layout.addStretch(1)
		btn_layout.addWidget(self.btn_export)
		btn_layout.addStretch(1)

		layout.addSpacing(12)  # add spacing between table and button
		layout.addLayout(btn_layout)



	@staticmethod
	def _fmt_price(value) -> str:
		if value is None or value == "":
			return ""
		try:
			return f"${float(value):,.2f}"
		except (TypeError, ValueError):
			return ""   

	# ------------------------------------------------------------------
	# Called by MainWindow when state changes or when you navigate here
		# ------------------------------------------------------------------
	# Called by MainWindow when state changes or when you navigate here
	def load_from_state(self, app_state):
		"""
		Build BOM from the current AppState using the new BOM calculator,
		and show it in the table.
		"""
		try:
			# 1) Build BOM rows from state
			result = build_bom_from_state(app_state)
			rows = getattr(result, "rows", []) or []

			# keep for export
			self._last_state = app_state
			self._last_rows = rows


			# 2) Header config line
			eff = getattr(app_state, "last_results_effective", {}) or {}
			inputs = getattr(app_state, "last_inputs", {}) or {}

			s = eff.get("series") or inputs.get("series")
			p = eff.get("parallel") or inputs.get("parallel")
			pdu = eff.get("pdu_count")
			heater_on = bool(getattr(app_state, "heater_enabled", False))

			cfg_str = f"Config: {s}s{p}p | PDMs: {pdu} | Heater: {'Enabled' if heater_on else 'Disabled'}"
			self.lbl_config.setText(cfg_str)

			# 3) Prepare table
			self.table.clearContents()
			self.table.setRowCount(len(rows))

			# 4) Fill table rows
			for row_idx, row in enumerate(rows):
				item_text      = row.item
				part_number    = row.partno or ""
				description    = row.desc
				quantity_text  = str(row.qty)
				units_text     = row.unit
				unit_price_txt = self._fmt_price(row.unit_price)
				line_total_txt = self._fmt_price(row.line_total)
				notes_text     = row.notes or ""

				self.table.setItem(row_idx, 0, QTableWidgetItem(item_text))
				self.table.setItem(row_idx, 1, QTableWidgetItem(part_number))
				self.table.setItem(row_idx, 2, QTableWidgetItem(description))
				self.table.setItem(row_idx, 3, QTableWidgetItem(quantity_text))
				self.table.setItem(row_idx, 4, QTableWidgetItem(units_text))
				self.table.setItem(row_idx, 5, QTableWidgetItem(unit_price_txt))
				self.table.setItem(row_idx, 6, QTableWidgetItem(line_total_txt))
				self.table.setItem(row_idx, 7, QTableWidgetItem(notes_text))

		except Exception as e:
			print("[BomPage.load_from_state] error:", e)
			self.table.setRowCount(0)




	def _build_export_basename(self) -> str:
		"""
		Builds a filename like '2s2p_heaterdisabled' from the last AppState.
		"""
		state = getattr(self, "_last_state", None)
		if state is None:
			return "bom"

		eff = getattr(state, "last_results_effective", {}) or {}
		inputs = getattr(state, "last_inputs", {}) or {}

		s = eff.get("series") or inputs.get("series") or 0
		p = eff.get("parallel") or inputs.get("parallel") or 0
		heater_on = bool(getattr(state, "heater_enabled", False))

		heater_str = "heaterenabled" if heater_on else "heaterdisabled"
		return f"{s}s{p}p_{heater_str}"



	def _on_export_clicked(self):
		"""
		Export current BOM to a CSV file (Excel-compatible),
		with a default name based on configuration.
		"""
		rows = getattr(self, "_last_rows", None)
		if not rows:
			print("[BOM export] No BOM rows to export yet.")
			return

		base = self._build_export_basename()
		default_path = f"{base}.csv"

		# Ask user where to save
		path, _ = QFileDialog.getSaveFileName(
			self,
			"Export BOM to Excel",
			default_path,
			"CSV Files (*.csv);;All Files (*)"
		)
		if not path:
			return

		import csv

		headers = [
			"Item",
			"Part Number",
			"Description",
			"Quantity",
			"Units",
			"Unit Price",
			"Line Total",
			"Notes",
		]

		try:
			with open(path, "w", newline="", encoding="utf-8") as f:
				writer = csv.writer(f)
				writer.writerow(headers)

				total_cost = 0.0

				for r in rows:
					qty = int(r.qty) if str(r.qty).isdigit() else 0

					if qty > 0:
					    unit_price_txt = "" if r.unit_price is None else f"${r.unit_price:.2f}"
					    line_total_txt = "" if r.line_total is None else f"${r.line_total:.2f}"
					else:
					    unit_price_txt = ""
					    line_total_txt = ""

					writer.writerow([
					    r.item,
					    r.partno or "",
					    r.desc,
					    r.qty,
					    r.unit,
					    unit_price_txt,
					    line_total_txt,
					    r.notes or "",
					])

					if r.line_total is not None:
					    try:
					        total_cost += float(r.line_total)
					    except (TypeError, ValueError):
					        pass
				# blank spacer row
				writer.writerow([])

				# total row (shows only under "Line Total")
				writer.writerow([
				    "", "", "", "", "",
				    "Total",
				    f"${total_cost:.2f}",
				    "",
				])



			print(f"[BOM export] Saved to {path}")
		except Exception as e:
			print("[BOM export] error while saving:", e)
