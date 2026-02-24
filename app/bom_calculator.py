"""
Inside this, i should eventually have
PRICE_MAP (copied from your Tk BOM page)

The logic that was in _build_basic_bom

A clean public function the UIs can call,
"""


# Created by Nabila Elbeheiry 
# Created on 		2025.11.09
# Last edited on 	2025.11.09



# app/bom_calculator.py

from typing import Dict, Any
# from .app_state import AppState  # only if you want to type-hint exactly; optional import
from dataclasses import dataclass
from typing import List, Optional

# Unit prices (USD) copied from the original Tk BOM
PRICE_MAP = {
	"67400-673": 57.27,       # 280mm series connector battery-to-battery
	"202-0000596": 157.89,    # Positive T-connector for power
	"202-0000595": 157.89,    # Negative T-connector for power
	"202-0000593": 90.87,
	"202-0000594": 71.27,
	"202-0000591": 71.27,
	"202-0000592": 71.27,
	"202-0000622": 277.91,    # 12mm UPC 600mm (PDM to System)
	"202-0000896": 538.15,    # 12mm UPC 1.5mm
	"202-0000897": 86.99,     # 1000mm series connector
	"202-0000118": 57.49,     # 20-pin Amphenol system connector
	"202-0000623": 25.06,     # Molex signal extension cable (600mm)
	"202-0000624": 30.35,     # Chogori heater extension cable (600mm)
	"202-0000626": 40.60,     # T-connector for heater power (female)
	"202-0000625": 36.88,     # T-connector for heater power (male)
	"202-0000633": 87.11,     # PDU to CMU positive
	"202-0000634": 87.11,     # PDU to CMU negative
	"202-0000632": 93.05,
	"202-0000631": 93.05,
	"67400-671": 72.59,
	"67400-672": 72.59,
	"03-58976-101": 850.00,   # IP HV-24 Battery System (no heater)
	"03-58976-102": 900.00,   # IP HV-24 Battery System (with heater)
	"903-09557-002": 1600.00, # IP HV Battery 450V PDU (SURLOK CONN)
}



# BOM data model
@dataclass
class BomRow:
	item: str
	partno: Optional[str]
	desc: str
	qty: int
	unit: str
	notes: str = ""
	unit_price: Optional[float] = None
	line_total: Optional[float] = None


@dataclass
class BomResult:
	rows: List[BomRow]


#def build_bom(series: int, parallel: int, cont_current_a: float, pdu_qty: int, pdu_auto_qty: int, heater_on: bool) -> list[dict]:
def build_bom_from_pdu(pdu_count: int) -> BomResult:
	"""
	Very first minimal BOM: only PDU row.
	Later we’ll extend this to include cables, connectors, etc.
	"""
	rows: List[BomRow] = []

	if pdu_count > 0:
		rows.append(
			BomRow(
				item="Power Distribution Module (PDM)",
				partno="903-09557-002",  # you can change or set to None if you prefer
				desc="IP HV Battery 450V PDU (SURLOK CONN)",
				qty=pdu_count,
				unit="pcs",
				notes="",  # e.g. "~120A continuous" later
			)
		)

	return BomResult(rows=rows)

def build_bom_from_state(app_state) -> BomResult:
	"""
	Adapter: extracts PDU count from AppState and calls the core BOM builder.

	It uses last_results_effective so that user overrides of PDU are respected.
	"""
	# Make sure we have a dict (in case it's None or not yet set)
	eff: Dict[str, Any] = getattr(app_state, "last_results_effective", {}) or {}


	# ---------------------------------------------------------------
	# Battery related code 
		# ---- Battery modules: derive from series/parallel + heater flag ----
	s = eff.get("series")
	p = eff.get("parallel")

	# fallback to last_inputs if needed
	if s is None or p is None:
		inputs = getattr(app_state, "last_inputs", {}) or {}
		s = inputs.get("series", 0)
		p = inputs.get("parallel", 0)

	try:
		s = int(s or 0)
		p = int(p or 0)
	except (TypeError, ValueError):
		s = p = 0

	modules = s * p

	from typing import List  # if not already imported at top
	rows: List[BomRow] = []

	if modules > 0:
		heater_on = getattr(app_state, "heater_enabled", False)
		if heater_on:
			batt_part = "03-58976-102"
			batt_desc = "IP HV-24 Battery System (Battery Pack Module, with heater)"
		else:
			batt_part = "03-58976-101"
			batt_desc = "IP HV-24 Battery System (Battery Pack Module, no heater)"

		rows.append(
			BomRow(
				item="Battery Module",
				partno=batt_part,
				desc=batt_desc,
				qty=modules,
				unit="pcs",
				notes=f"{s}s{p}p total modules",
			)
		)


	
	# ------------------------------------------------------------
	# PDU
	pdu_count = eff.get("pdu_count")  # could be None, int, etc.

	try:
		pdu_count_int = int(pdu_count) if pdu_count is not None else 0
	except (TypeError, ValueError):
		pdu_count_int = 0

	if pdu_count_int < 0:
		pdu_count_int = 0

	# ---- Append PDU rows to the BOM ----
	pdu_result = build_bom_from_pdu(pdu_count_int)
	rows.extend(pdu_result.rows)

	# ---- PDM to System Cables (placeholder, TBD) ----
		# ---- PDM to System Cable (12mm UPC 600mm) ----
	if pdu_count_int == 1:
		sys_to_pdm_qty = 1
		sys_to_pdm_note = ""
	else :
		sys_to_pdm_qty = ""   # leave quantity blank (matches Tk behavior)
		sys_to_pdm_note = "TBD for multi-PDM layouts"

	rows.append(
		BomRow(
			item="PDM to System Cables",
			partno="202-0000622",
			desc="12mm UPC 600mm",
			qty=sys_to_pdm_qty,
			unit="pcs",
			notes=sys_to_pdm_note,
		)
	)


	# ------------------------------------------------------
	# ---- 80mm Signal output Cable (for testing) ----
	if pdu_count_int > 0:
		rows.append(
			BomRow(
				item="Signal output Cable (for testing)",
				partno="202-0000118",
				desc="80mm Signal output Cable (for testing)",
				qty=pdu_count_int,   # 1 PDM -> 1, 2 PDMs -> 2
				unit="pcs",
				notes="",
			)
		)


	# ------------------------------------------------------
	# POWER CABLE PDU INPUT (+/-) + T-connectors (diagram logic)

	pdm_qty = pdu_count_int
	parallel = p

	if pdm_qty <= 0 or parallel <= 0:
		pass

	# -------------------------
	# Case A: 1 PDM
	elif pdm_qty == 1:
		# 1p or 2p -> use 0633/0634
		if parallel <= 2:
			rows.append(
				BomRow(
					item="POWER CABLE PDU INPUT (Positive)",
					partno="202-0000633",
					desc="POWER CABLE PDU INPUT, 9557 AMPHENOL CR-502008-648",
					qty=parallel,   # 1p->1, 2p->2
					unit="pcs",
					notes="",
				)
			)
			rows.append(
				BomRow(
					item="POWER CABLE PDU INPUT (Negative)",
					partno="202-0000634",
					desc="POWER CABLE PDU INPUT, 9557 AMPHENOL CR-502009-648",
					qty=parallel,
					unit="pcs",
					notes="",
				)
			)

			# No T-connectors for <=2p
			rows.append(BomRow("POWER T CABLE (Positive)", "202-0000596",
							   "POWER T CABLE, 9557 AMPHENOL CR-502002-648", 0, "pcs", ""))
			rows.append(BomRow("POWER T CABLE (Negative)", "202-0000595",
							   "POWER T CABLE, 9557 AMPHENOL CR-502001-648", 0, "pcs", ""))

		# >2p -> DO NOT use 0633/0634 (per your diagram)
		else:
			# add the 4 special cables (each 1x)
			rows.append(
				BomRow(
					item="POWER CABLE RED",
					partno="202-0000594",
					desc="POWER CABLE RED, 9557 AMPHENOL CR-502006-648",
					qty=1,
					unit="pcs",
					notes="Used when parallel >2 with 1 PDM",
				)
			)
			rows.append(
				BomRow(
					item="POWER CABLE RED",
					partno="202-0000593",
					desc="POWER CABLE RED, 9557 AMPHENOL CR-502005-648",
					qty=1,
					unit="pcs",
					notes="Used when parallel >2 with 1 PDM",
				)
			)
			rows.append(
				BomRow(
					item="POWER CABLE BLACK",
					partno="202-0000592",
					desc="POWER CABLE BLACK, 9557 AMPHENOL CR-502004-648",
					qty=1,
					unit="pcs",
					notes="Used when parallel >2 with 1 PDM",
				)
			)
			rows.append(
				BomRow(
					item="POWER CABLE BLACK",
					partno="202-0000591",
					desc="POWER CABLE BLACK, 9557 AMPHENOL CR-502003-648",
					qty=1,
					unit="pcs",
					notes="Used when parallel >2 with 1 PDM",
				)
			)

			# T-connectors: diagram says "No of parallel * 0596/0595"
			rows.append(
				BomRow(
					item="POWER T CABLE (Positive)",
					partno="202-0000596",
					desc="POWER T CABLE, 9557 AMPHENOL CR-502002-648",
					qty=parallel,
					unit="pcs",
					notes="No of parallel",
				)
			)
			rows.append(
				BomRow(
					item="POWER T CABLE (Negative)",
					partno="202-0000595",
					desc="POWER T CABLE, 9557 AMPHENOL CR-502001-648",
					qty=parallel,
					unit="pcs",
					notes="No of parallel",
				)
			)

	# -------------------------
	# Case B: 2 PDMs
	else:  # pdm_qty >= 2
		if parallel <= 4:
			# 2PDMs -> 2p/3p/4p uses 0633/0634 with qty = p (per diagram)
			rows.append(
				BomRow(
					item="POWER CABLE PDU INPUT (Positive)",
					partno="202-0000633",
					desc="POWER CABLE PDU INPUT, 9557 AMPHENOL CR-502008-648",
					qty=parallel,
					unit="pcs",
					notes="",
				)
			)
			rows.append(
				BomRow(
					item="POWER CABLE PDU INPUT (Negative)",
					partno="202-0000634",
					desc="POWER CABLE PDU INPUT, 9557 AMPHENOL CR-502009-648",
					qty=parallel,
					unit="pcs",
					notes="",
				)
			)

			# No T-connectors shown for <=4p with 2 PDMs in your diagram
			rows.append(BomRow("POWER T CABLE (Positive)", "202-0000596",
							   "POWER T CABLE, 9557 AMPHENOL CR-502002-648", 0, "pcs", ""))
			rows.append(BomRow("POWER T CABLE (Negative)", "202-0000595",
							   "POWER T CABLE, 9557 AMPHENOL CR-502001-648", 0, "pcs", ""))

		else:
			# Your diagram explicitly says this case is unknown / not decided
			rows.append(
				BomRow(
					item="POWER CABLE PDU INPUT (Positive)",
					partno="202-0000633",
					desc="POWER CABLE PDU INPUT, 9557 AMPHENOL CR-502008-648",
					qty="",
					unit="pcs",
					notes="TBD: parallel >4 split among PDUs",
				)
			)
			rows.append(
				BomRow(
					item="POWER CABLE PDU INPUT (Negative)",
					partno="202-0000634",
					desc="POWER CABLE PDU INPUT, 9557 AMPHENOL CR-502009-648",
					qty="",
					unit="pcs",
					notes="TBD: parallel >4 split among PDUs",
				)
			)
			rows.append(
				BomRow(
					item="POWER T CABLE (Positive)",
					partno="202-0000596",
					desc="POWER T CABLE, 9557 AMPHENOL CR-502002-648",
					qty="",
					unit="pcs",
					notes="TBD for parallel >4",
				)
			)
			rows.append(
				BomRow(
					item="POWER T CABLE (Negative)",
					partno="202-0000595",
					desc="POWER T CABLE, 9557 AMPHENOL CR-502001-648",
					qty="",
					unit="pcs",
					notes="TBD for parallel >4",
				)
			)



	# -------------------------------------------------------
	# -----------------------------------------------------
	# # Series connection cables (+ optional extension)
	# ---- Surlock Series Connection Cables (+ optional extension) ----
	# quantity = p * (s - 1), never negative
	series_conn_qty = max(0, p * (s - 1))

	# read "Are battery modules spaced far apart?" flag from AppState
	ext_flags = getattr(app_state, "extensions", {}) or {}
	ext_series = bool(ext_flags.get("series", False))

	if ext_series:
		part_no = "202-0000897"
		desc = "1000mm series connector for battery to battery"
	else:
		part_no = "67400-673"
		desc = "280mm series connector for battery to battery"

	rows.append(
		BomRow(
			item="Surlock Series Connection Cables",
			partno=part_no,
			desc=desc,
			qty=series_conn_qty,
			unit="pcs",
			notes=f"{p} x ({s}-1)",
		)
	)



	# ------------------------------------------------
	# Molex signal cable 
		# ---- Molex signal extension cable ----
	ext_flags = getattr(app_state, "extensions", {}) or {}
	ext_molex = bool(ext_flags.get("molex_signal_ext", False))

	pdm_qty = pdu_count_int
	base_molex = 2 if pdm_qty == 1 else 4
	molex_qty  = base_molex * (2 if ext_molex else 1)

	rows.append(
		BomRow(
			item="Molex signal extension cable",
			partno="202-0000623",
			desc="Molex signal communication extension cable (600mm)",
			qty=molex_qty,
			unit="pcs",
			notes=f"{pdm_qty} PDM(s)" + (" + extension" if ext_molex else ""),
		)
	)


	# ------------------------------------------------------
	# ---- Heater cables (extension + Y) ----
	heater = bool(getattr(app_state, "heater_enabled", False))
	pdm_qty = pdu_count_int
	parallel = p

	heater_ext_qty = 0
	heater_y_male_qty = 0
	heater_y_female_qty = 0
	heater_note = ""

	if not heater:
		heater_ext_qty = 0
		heater_y_qty = 0
		heater_note = "Heater disabled"

	else:
		if pdm_qty == 1:
			# 1 PDM: always 2 extension cables
			heater_ext_qty = 2

			# Y cable only when parallel > 1, qty = 2 * parallel
			#heater_y_qty = 0 if parallel == 1 else (2 * parallel)
			if parallel == 1:
				heater_y_male_qty = 0
				heater_y_female_qty = 0
			else:
				heater_y_male_qty = parallel
				heater_y_female_qty = parallel
		else:
			# 2 PDMs: diagram says IDK -> keep TBD / blank
			heater_ext_qty = ""
			heater_y_male_qty = ""
			heater_y_female_qty = ""
			heater_note = "TBD for 2 PDM layouts (diagram: IDK)"

	# Heater Power Extension Cable
	rows.append(
		BomRow(
			item="Heater Power Extension Cable",
			partno="202-0000624",
			desc="HEATER POWER EXTEND CABLE, 8976 CHOGORI",
			qty=heater_ext_qty,
			unit="pcs",
			notes=heater_note,
		)
	)

	# Heater Y Power Cable (Male)
	rows.append(
		BomRow(
			item="Heater Y Power Cable (Male)",
			partno="202-0000625",
			desc="HEATER Y POWER CABLE, 8976 male",
			qty=heater_y_male_qty,
			unit="pcs",
			notes=("No of parallel" if (heater and pdm_qty == 1 and parallel > 1) else heater_note),
		)
	)

	# Heater Y Power Cable (Female)
	rows.append(
		BomRow(
			item="Heater Y Power Cable (Female)",
			partno="202-0000626",
			desc="HEATER Y POWER CABLE, 8976 female",
			qty=heater_y_female_qty,
			unit="pcs",
			notes=("No of parallel" if (heater and pdm_qty == 1 and parallel > 1) else heater_note),
		)
	)




	# ---- Append PDM row(s) for prices----
	#pdu_result = build_bom_from_pdu(pdu_count_int)
	#rows.extend(pdu_result.rows)

	# ---- Apply prices to all rows ----
	for r in rows:
		price = PRICE_MAP.get(r.partno)
		r.unit_price = price

		if price is not None:
			# qty might be int or something else (e.g. "" for TBD lines)
			qty_val = r.qty
			try:
				qty_num = int(qty_val)
			except (TypeError, ValueError):
				qty_num = None

			if qty_num is not None and qty_num > 0:
				r.line_total = round(price * qty_num, 2)
			else:
				r.line_total = None
		else:
			r.line_total = None

	return BomResult(rows=rows)

