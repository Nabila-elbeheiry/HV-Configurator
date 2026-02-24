from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy, QGridLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from pathlib import Path


class SchematicPage(QWidget):
	def __init__(self):
		super().__init__()

		self._series = 0
		self._parallel = 0
		self._pdu_count = 0


		# setting image path
		self._batt_image_path = self._resolve_image_path()
		self._pdu_image_path = self._resolve_pdu_image_path()
		self._batt_pixmap = QPixmap(str(self._batt_image_path))
		self._pdu_pixmap = QPixmap(str(self._pdu_image_path))


		layout = QVBoxLayout(self)		#Creates a vertical layout attached to self. All child widgets added to the layout are stacked top → bottom.
		layout.setContentsMargins(0, 0, 0, 0) 	#This controls the empty padding between the layout and the widget’s edges.
		layout.setSpacing(8)					#Controls the vertical gap between items inside the layout.

		#Title
		self.lbl_title = QLabel("Schematics")
		self.lbl_title.setAlignment(Qt.AlignCenter)
		self.lbl_title.setStyleSheet("font-size: 18px; font-weight: 600;")
		self.lbl_config = QLabel("")
		self.lbl_config.setAlignment(Qt.AlignCenter)
		self.lbl_config.setStyleSheet("font-size: 12px;")
		layout.addWidget(self.lbl_title)
		layout.addWidget(self.lbl_config)

		# ONE grid for everything
		self.grid_widget = QWidget()
		self.grid = QGridLayout(self.grid_widget)
		self.grid.setContentsMargins(0, 0, 0, 0)
		self.grid.setHorizontalSpacing(4)				#Sets gaps between cells
		self.grid.setVerticalSpacing(4)
		self.grid.setAlignment(Qt.AlignCenter)
		self.grid_widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred) #preferred = use hint but flexiable. sizeHint() → ideal size
		layout.addWidget(self.grid_widget, 10)	#After minimum sizes are satisfied, Any remaining space is distributed,According to stretch factors

		if not self._batt_pixmap.isNull():
			self._rebuild()

	def _resolve_image_path(self) -> Path:
		this_file = Path(__file__).resolve()
		project_root = this_file.parents[3]
		return project_root / "Pic" / "Battery.png"

	def _resolve_pdu_image_path(self) -> Path:
		this_file = Path(__file__).resolve()
		project_root = this_file.parents[3]
		return project_root / "Pic" / "PDU.png"

	def _clear_grid(self):
		while self.grid.count():
			item = self.grid.takeAt(0)
			w = item.widget()
			if w is not None:
				w.deleteLater()

	def _rebuild(self):
		if self._batt_pixmap.isNull():
			return

		self._clear_grid()

		series = max(1, int(self._series))
		parallel = max(1, int(self._parallel))
		pdu_count = max(0, int(self._pdu_count))

		has_pdu_col = (pdu_count > 0 and not self._pdu_pixmap.isNull())
		cols = series + (1 if has_pdu_col else 0)

		# available area inside the grid widget
		avail_w = max(1, self.grid_widget.width())
		avail_h = max(1, self.grid_widget.height())

		hspace = self.grid.horizontalSpacing()
		vspace = self.grid.verticalSpacing()

		# compute cell size so the grid fills the widget
		cell_w = (avail_w - hspace * (cols - 1)) // cols
		cell_h = (avail_h - vspace * (parallel - 1)) // parallel

		# battery pixmap should fit inside its cell
		batt_w = int(cell_w * 0.92)
		batt_h = int(cell_h * 0.85)

		batt_pix = self._batt_pixmap.scaled(
			max(20, batt_w), max(20, batt_h),
			Qt.KeepAspectRatio, Qt.SmoothTransformation
		)

		# draw batteries
		for r in range(parallel):
			for c in range(series):
				lbl = QLabel()
				lbl.setAlignment(Qt.AlignCenter)
				lbl.setPixmap(batt_pix)
				self.grid.addWidget(lbl, r, c)

		# draw PDUs in the extra column (vertically centered)
		if has_pdu_col:
			pdu_col = series

			# choose pdu size relative to battery cell
			pdu_size = int(min(cell_w, cell_h) * 0.85)
			pdu_pix = self._pdu_pixmap.scaled(
				max(20, pdu_size), max(20, pdu_size),
				Qt.KeepAspectRatio, Qt.SmoothTransformation
			)

			start_row = max(0, (parallel - pdu_count) // 2)
			for i in range(pdu_count):
				lbl = QLabel()
				lbl.setAlignment(Qt.AlignCenter)
				lbl.setPixmap(pdu_pix)
				self.grid.addWidget(lbl, start_row + i, pdu_col)


	def resizeEvent(self, event):
		super().resizeEvent(event)
		self._rebuild()   # re-scale pixmaps to fill available area

	def load_from_state(self, state):
		eff = getattr(state, "last_results_effective", {}) or {}
		inputs = getattr(state, "last_inputs", {}) or {}

		s = eff.get("series") or inputs.get("series") or 1
		p = eff.get("parallel") or inputs.get("parallel") or 1
		pdu = eff.get("pdu_count") or 0

		self._series = max(1, int(s))
		self._parallel = max(1, int(p))
		self._pdu_count = max(0, int(pdu))

		self.lbl_config.setText(
			f"Config: {self._series}s{self._parallel}p | "
			f"PDMs: {self._pdu_count}"
		)

		self._rebuild()
