from chamber_view import ChamberView
from theme import THEME

class Chamber1(ChamberView):
    def __init__(self, next_callback=None):
        super().__init__(
            "Chamber 1: Acid Digester", 
            ["Temperature", "Pressure", "Acidity (pH)"],
            [
                {"title": "Temperature Trend", "color": THEME['danger']},
                {"title": "Pressure Trend", "color": THEME['accent']},
                {"title": "pH Level Trend", "color": THEME['warning']}
            ],
            next_callback=next_callback,
            next_label="H2 Generator"
        )
