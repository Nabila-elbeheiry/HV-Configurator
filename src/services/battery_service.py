from app.processor import compute_pack
from app.pdu_calculator import compute_pdu_sizing
#from app.bom_calculator import build_bom

def compute_system_overview(params: dict) -> dict:
	try:
		s = int(params.get("series", 0))
		p = int(params.get("parallel", 0))

		pack = compute_pack(s, p)
		pdu  = compute_pdu_sizing(pack)   # <- now imported

		out = {"series": s, "parallel": p, **pack, **pdu}
		# print("SERVICE out:", out)	#DEBUG
		return out
	except Exception as e:
		return {"error": str(e)}


def compute_bom(inputs: dict, results: dict, heater_on: bool) -> list[dict]:
	s = int(inputs.get("series", 0) or 0)
	p = int(inputs.get("parallel", 0) or 0)
	cont = float(results.get("cont_current_a", 0.0) or 0.0)

	pdu_auto = int(results.get("pdm_auto_qty") or 1)
	pdu_qty  = int(results.get("pdm_qty")      or pdu_auto)

	return build_bom(
		series=inputs.get("series"),
		parallel=inputs.get("parallel"),
		cont_current_a=results.get("cont_current_a"),
		pdu_qty=results.get("pdu_qty"),
		pdu_auto_qty=results.get("pdu_auto_qty"),
		heater_on=config.get("heater", False),
		extensions=extensions,
	)
