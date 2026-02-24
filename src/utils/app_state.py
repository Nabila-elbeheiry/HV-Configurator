#Lightweight UI state cache.
"""
	Shared runtime memory for the application.
	- last_inputs:          inputs from Home page (e.g., {"series": 3, "parallel": 5})
	- last_results_raw:     raw results from service (pack + computed PDU)
	- user_pdu_override:    user's chosen PDU count (None = no override)
	- last_results_effective: raw merged with override (used by UI/BOM/export)
"""

from __future__ import annotations  # optional but nice for forward refs
from typing import Dict, Any, Optional, Callable
from PySide6.QtCore import QObject



class AppState(QObject):
	def __init__(self, parent=None):
		super().__init__(parent)

		# ---------------------------------------------------
		# -- initialization and assiginning default value --- 
		self.last_inputs: Dict[str, Any] = {}			
		self.last_results_raw: Dict[str, Any] = {}		
		self.user_pdu_override: Optional[int] = None    
		self.last_results_effective: Dict[str, Any] = {}
		self.heater_enabled = False
		#self.ext_series = False           # long series cables
		#self.ext_molex  = False           # molex signal extension
		self.extensions = {
			"series": False,
			"molex_signal_ext": False,
		}


	# ---- lifecycle helpers ---------------------------------------------------
	# Purpose: wipe the slate clean (e.g., when starting a new project).
	# don’t need to call it yet — since each run starts with a new AppState().
	def reset(self) -> None:
		self.last_inputs.clear()				#forgets the last S/P inputs.
		self.last_results_raw.clear()			#forgets the raw results you got back from the service
		self.user_pdu_override = None			#removes any user-chosen PDU count.
		self.last_results_effective.clear()		#clears the merged/effective results shown in the UI/BOM/export.



	# -- Call it when  user changes the PDU selector in the Config page --
	def set_pdu_override(
		self,
		override_count: Optional[int],
		*,
		recompute_fn: Optional[Callable[[Dict[str, Any], Optional[int]], Dict[str, Any]]] = None,
	) -> None:
		self.user_pdu_override = override_count					# Store the new override in the state object.
																# After this, you can ask self.user_pdu_override anywhere and know what the user chose.
		self._rebuild_effective(recompute_fn=recompute_fn)		# rebuilds last_results_effective so UI (BOM/Overview) reflect the selection.
																# It forwards the same recompute_fn callback down:
																# If you passed a function, it gets used. and If nothing, it stays None.


	
	def _rebuild_effective(
		self,
		*,
		recompute_fn: Optional[Callable[[Dict[str, Any], Optional[int]], Dict[str, Any]]] = None,
	) -> None:
		raw = self.last_results_raw or {}

		if recompute_fn is not None:
			try:
				self.last_results_effective = recompute_fn(raw, self.user_pdu_override)
				return
			except Exception:
				# fall back to a simple merge if recompute fails
				pass

		# Fallback: simple merge (no recalculation of headroom/status)
		eff = dict(raw)
		computed_count = raw.get("pdu_count")
		if self.user_pdu_override is not None:
			eff["pdu_count"] = self.user_pdu_override
			eff["pdu_source"] = "user_override"
		else:
			eff["pdu_count"] = computed_count
			eff["pdu_source"] = "computed"

		self.last_results_effective = eff
