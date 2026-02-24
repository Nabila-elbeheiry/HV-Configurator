from dataclasses import dataclass

"""
#defining cells 
#This defines one physical cell.
s → which series column it belongs to

p → which parallel row it belongs to

id → human-readable label (C1, C2, …)
"""
@dataclass
class Cell:
    s: int
    p: int
    id: str



class BatteryTopology:
    def __init__(self, series: int, parallel: int):
        self.series = series
        self.parallel = parallel
        self.cells = self._build_cells()

    def _build_cells(self):					#build a grid
        cells = []
        idx = 1
        for s in range(self.series):
            for p in range(self.parallel):
                cells.append(Cell(s=s, p=p, id=f"C{idx}"))
                idx += 1
        return cells
