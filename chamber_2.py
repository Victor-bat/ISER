from chamber_view import ChamberView
from theme import THEME

class Chamber2(ChamberView):
    def __init__(self, next_callback=None):
        super().__init__(
            "Chamber 2: Electrolysis Unit",
            ["Voltage", "Current", "pH of Electrolyte", "Temperature"],
            [
                {"title": "Voltage", "color": THEME['accent']},
                {"title": "Current", "color": "#2979FF"},
                {"title": "pH Level", "color": THEME['warning']},
                {"title": "Temperature", "color": THEME['danger']}
            ],
            next_callback=next_callback,
            next_label="Plasma Reactor"
        )
