"""
client/ui/theme.py

Monochrome by design: black and white only. The single exception is the
focus letter in the reader, which stays red so the eye has one fixed
anchor point on an otherwise neutral screen.

Night mode is the default.
"""

DARK = {
    "bg": "#000000",
    "surface": "#000000",
    "surface_alt": "#1C1C1C",
    "line": "#FFFFFF",
    "line_dim": "#4A4A4A",
    "text": "#FFFFFF",
    "text_dim": "#9A9A9A",
    "invert_bg": "#FFFFFF",
    "invert_text": "#000000",
    "pivot": "#E8102B",
}

LIGHT = {
    "bg": "#FFFFFF",
    "surface": "#FFFFFF",
    "surface_alt": "#EFEFEF",
    "line": "#000000",
    "line_dim": "#B5B5B5",
    "text": "#000000",
    "text_dim": "#666666",
    "invert_bg": "#000000",
    "invert_text": "#FFFFFF",
    "pivot": "#D8002A",
}

TOUCH_HEIGHT = 56


def palette(night_mode: bool) -> dict:
    return DARK if night_mode else LIGHT


def stylesheet(night_mode: bool) -> str:
    c = palette(night_mode)
    return f"""
    QWidget {{
        background-color: {c['bg']};
        color: {c['text']};
        font-family: "DejaVu Sans", "Segoe UI", Arial, sans-serif;
    }}
    QLabel#screenTitle {{
        font-size: 20px;
        font-weight: bold;
        letter-spacing: 2px;
    }}
    QLabel#groupTitle {{
        font-size: 13px;
        font-weight: bold;
        letter-spacing: 2px;
        color: {c['text_dim']};
        border-bottom: 1px solid {c['line_dim']};
        padding: 14px 0 4px 0;
    }}
    QLabel#hint {{
        color: {c['text_dim']};
        font-size: 13px;
    }}

    /* Plain rectangles - no rounded corners, no fills. */
    QPushButton {{
        background-color: {c['bg']};
        color: {c['text']};
        font-size: 18px;
        border: 1px solid {c['line']};
        border-radius: 0px;
        padding: 14px;
    }}
    QPushButton:focus {{
        background-color: {c['invert_bg']};
        color: {c['invert_text']};
    }}
    QPushButton:pressed {{
        background-color: {c['invert_bg']};
        color: {c['invert_text']};
    }}
    QPushButton:disabled {{
        color: {c['text_dim']};
        border-color: {c['line_dim']};
    }}
    QPushButton#ghost {{
        border: 1px solid {c['line_dim']};
        font-size: 16px;
        padding: 8px 12px;
    }}
    QPushButton#icon {{
        border: 1px solid {c['line_dim']};
        font-size: 22px;
        padding: 6px;
    }}
    QPushButton#flat {{
        border: none;
        font-size: 24px;
        padding: 4px 10px;
    }}

    QScrollArea {{ border: none; }}
    QLineEdit {{
        background-color: {c['bg']};
        color: {c['text']};
        border: 1px solid {c['line']};
        border-radius: 0px;
        padding: 10px;
        font-size: 16px;
    }}
    QSlider::groove:horizontal {{
        height: 2px;
        background: {c['line_dim']};
    }}
    QSlider::handle:horizontal {{
        background: {c['text']};
        width: 18px;
        height: 18px;
        margin: -9px 0;
        border-radius: 0px;
    }}
    QCheckBox {{ font-size: 16px; padding: 8px 0; }}
    QCheckBox::indicator {{
        width: 18px; height: 18px;
        border: 1px solid {c['line']};
        background: {c['bg']};
    }}
    QCheckBox::indicator:checked {{
        background: {c['text']};
    }}
    QProgressBar {{
        background: {c['surface_alt']};
        border: none;
        height: 3px;
        text-align: center;
        color: transparent;
    }}
    QProgressBar::chunk {{ background: {c['text']}; }}
    """
