# app/pdu_calculator.py
from typing import Dict, Any, Optional


def compute_pdu_sizing(pack_result: Dict[str, Any], *, force_count: Optional[int] = None) -> Dict[str, Any]:
	"""
	Simple PDU sizing.
	- If force_count is None: choose count from required continuous current.
	- If force_count >= 1: use that exact count and recompute totals/headroom/status.
	"""


	# Extract continuous current requirement
	required_cont = float(pack_result.get("cont_current_a", 0.0) or 0.0)	#looks for "cont_current_A" inside the dictionary pack_result.
																				#If  exists, it returns its value
																				# If the key doesn’t exist, it returns the default value 0.0.


	# Per-PDU spec (fixed for now)
	PDU_LIMIT = 350.0  # A continuous per PDU

	#  Decide count
	if force_count is not None and force_count >= 1:
		pdu_count = int(force_count)
		pdu_source = "user_override"
		note = f"User forced {pdu_count} PDU(s)."
	else:
		# your original 1-or-2 rule; or use ceil(required/PDU_LIMIT) for N-of-many
		pdu_count = 2 if required_cont > PDU_LIMIT else 1
		pdu_source = "computed"
		note = (
			f"Used 2 PDUs because {required_cont:.1f} A > {PDU_LIMIT:.1f} A."
			if pdu_count == 2 else
			f"Used 1 PDU (within {PDU_LIMIT:.1f} A limit)."
		)

	#  Compute total available current and headroom
	total_limit = pdu_count * PDU_LIMIT													# total continuous capacity available from the chosen PDUs.
	

	return {
		"pdu_model": "Simple-PDU-350A",
		"pdu_count": pdu_count,
		"pdu_source": pdu_source,              # provenance
		"per_pdu_limit_A": PDU_LIMIT,
		"total_limit_A": total_limit,
		#"status": status,
		"warnings": [note],
	}


"""
# ------------- compatibility wrapper (for existing imports) -------------
def validate_with_default_pdu(pack_result: Dict[str, Any], **kwargs) -> Dict[str, Any]:
	
	#Compatibility helper to keep other parts of the app working unchanged.
	#Just calls compute_pdu_sizing() with simple logic.
	
	return compute_pdu_sizing(pack_result)

	"""
