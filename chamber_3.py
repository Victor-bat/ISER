from chamber_view import ChamberView
from theme import THEME

class Chamber3(ChamberView):
    def __init__(self, next_callback=None):
        super().__init__(
            "Chamber 3: PECVD Reactor",
            [
                "Input Power", "Operating Voltage", "Operating Current", 
                "Pressure", "Vacuum Level", "Gas Flow Rate", "Ion Energy"
            ],
            [
                {"title": "Input Power (W)", "color": THEME['accent']},
                {"title": "Operating Voltage (V)", "color": THEME['warning']},
                {"title": "Operating Current (A)", "color": THEME['info']},
                {"title": "Pressure (Torr)", "color": THEME['danger']},
                {"title": "Vacuum Level (Torr)", "color": "#AB47BC"},
                {"title": "Gas Flow Rate (sccm)", "color": THEME['success']},
                {"title": "Ion Energy (eV)", "color": "#FF7043"}
            ],
            next_callback=next_callback,
            next_label="Cryo Recovery"
        )
