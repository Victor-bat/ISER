
THEME = {
    "bg_app": "#121212",
    "bg_panel": "#1e1e1e",
    "bg_nav": "#181818",
    "text_main": "#ffffff",
    "text_dim": "#888888",
    "accent": "#00e5ff",
    "success": "#00E676",
    "danger": "#FF5252",
    "warning": "#FFC107",
    "border": "#333333",
    "table_alt": "#262626"
}

STYLES = f"""
QMainWindow {{ background-color: {THEME['bg_app']}; color: white; }}
QWidget {{ font-family: 'Segoe UI', sans-serif; }}
QWidget#Sidebar {{ background-color: {THEME['bg_nav']}; border-right: 1px solid {THEME['border']}; }}
QPushButton.NavBtn {{
    text-align: left; padding: 15px 20px; border: none; background-color: transparent; 
    color: {THEME['text_dim']}; font-size: 14px; font-weight: bold;
}}
QPushButton.NavBtn:hover {{ background-color: #252525; color: white; }}
QPushButton.NavBtn:checked {{ 
    background-color: {THEME['bg_panel']}; color: {THEME['accent']}; 
    border-left: 4px solid {THEME['accent']};
}}
QFrame#Footer {{ background-color: {THEME['bg_panel']}; border-top: 1px solid {THEME['border']}; }}
QPushButton.ControlBtn {{
    padding: 10px 20px; border-radius: 4px; font-weight: bold; font-size: 13px;
}}
QPushButton#BtnStart {{ background-color: {THEME['success']}; color: black; }}
QPushButton#BtnPause {{ background-color: {THEME['warning']}; color: black; }}
QPushButton#BtnStop {{ background-color: {THEME['danger']}; color: white; }}
QTableWidget {{
    background-color: {THEME['bg_panel']};
    gridline-color: {THEME['border']};
    border: 1px solid {THEME['border']};
    font-size: 14px;
}}
QTableWidget::item {{ padding: 5px; }}
QHeaderView::section {{
    background-color: #2d2d2d;
    color: {THEME['text_dim']};
    padding: 5px;
    border: 1px solid {THEME['border']};
    font-weight: bold;
}}
"""
