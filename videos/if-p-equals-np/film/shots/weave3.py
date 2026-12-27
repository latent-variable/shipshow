"""weave, but in 'tie' the thread joins the timetable, the lorry and the sudoku only. Nobody has shown the bitcoin key is among the hardest, so it stays loose."""
from shots.weave import Shot as Weave


class Shot(Weave):
    def set_tie(self):
        super().set_tie(); self.J = self.J[:2]
