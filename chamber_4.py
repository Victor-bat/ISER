from chamber_view import ChamberView
from theme import THEME

class Chamber4(ChamberView):
    def __init__(self, next_callback=None):
        super().__init__(
            "Chamber 4: Cryogenic Condenser",
            ["Coolant Temp", "Recovery Rate", "Pump Load"],
            [{"title": "Cooling Temperature", "color": THEME['success']}]
        )
