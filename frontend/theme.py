
THEME = {
    "bg_app": "#0a0a0a",
    "bg_panel": "#141414",
    "bg_nav": "#0f0f0f",
    "bg_dark": "#050505",
    "text_main": "#ffffff",
    "text_dim": "#a0a0a0",
    "accent": "#00E5FF",  # Cyan accent like Neon
    "accent_glow": "rgba(0, 229, 255, 0.15)",
    "success": "#00C853",
    "danger": "#FF1744",
    "warning": "#FFD600",
    "info": "#2979FF",
    "border": "#2a2a2a",
    "table_header": "#1f1f1f",
    "table_alt": "#1a1a1a"
}

STYLES = f"""
QMainWindow {{ background-color: {THEME['bg_app']}; color: {THEME['text_main']}; }}
QWidget {{ font-family: 'Segoe UI', 'Roboto', sans-serif; font-size: 14px; }}

/* Sidebar Styling */
QWidget#Sidebar {{ 
    background-color: {THEME['bg_nav']}; 
    border-right: 1px solid {THEME['border']}; 
}}
QLabel#AppTitle {{
    font-size: 28px; font-weight: 900; letter-spacing: 2px;
    color: {THEME['accent']}; margin-bottom: 30px; margin-top: 10px;
}}

/* Navigation Buttons */
QPushButton.NavBtn {{
    text-align: left; padding: 12px 24px; border: none; background-color: transparent; 
    color: {THEME['text_dim']}; font-size: 14px; font-weight: 600; border-radius: 8px;
    margin: 2px 10px;
}}
QPushButton.NavBtn:hover {{ 
    background-color: #1a1a1a; color: white; 
}}
QPushButton.NavBtn:checked {{ 
    background-color: {THEME['accent_glow']}; 
    color: {THEME['accent']}; 
    border-left: 3px solid {THEME['accent']};
}}

/* Global Status Box */
QFrame#StatusBox {{
    background-color: {THEME['bg_panel']}; 
    border: 1px solid {THEME['border']}; 
    border-radius: 12px;
}}
QLabel#StatusLabel {{
    color: {THEME['text_main']}; font-weight: bold; font-family: 'Consolas', monospace; font-size: 14px;
}}

/* Footer Controls */
QPushButton.ControlBtn {{
    padding: 10px 0; border-radius: 6px; font-weight: bold; font-size: 12px; border: none;
}}
QPushButton#BtnStart {{ background-color: {THEME['success']}; color: black; }}
QPushButton#BtnStart:hover {{ background-color: #00e676; }}

QPushButton#BtnPause {{ background-color: {THEME['warning']}; color: black; }}
QPushButton#BtnPause:hover {{ background-color: #ffea00; }}

QPushButton#BtnStop {{ background-color: {THEME['danger']}; color: white; }}
QPushButton#BtnStop:hover {{ background-color: #ff5252; }}

/* Tables */
QTableWidget {{
    background-color: {THEME['bg_panel']};
    gridline-color: {THEME['border']};
    border: 1px solid {THEME['border']};
    border-radius: 8px;
    font-size: 13px;
}}
QTableWidget::item {{ padding: 8px; }}
QHeaderView::section {{
    background-color: {THEME['table_header']};
    color: {THEME['text_dim']};
    padding: 8px;
    border: none;
    border-bottom: 2px solid {THEME['border']};
    font-weight: bold; text-transform: uppercase; font-size: 11px; letter-spacing: 0.5px;
}}

/* Graph Containers */
QFrame.GraphCard {{
    background-color: {THEME['bg_panel']};
    border: 1px solid {THEME['border']};
    border-radius: 12px;
}}

/* Next Step Button */
QPushButton.NextStepBtn {{
    background-color: transparent;
    border: 1px solid {THEME['border']};
    color: {THEME['text_dim']};
    padding: 10px 20px;
    border-radius: 20px;
    font-weight: bold;
}}
QPushButton.NextStepBtn:hover {{
    border-color: {THEME['accent']};
    color: {THEME['accent']};
    background-color: {THEME['accent_glow']};
}}

"""
