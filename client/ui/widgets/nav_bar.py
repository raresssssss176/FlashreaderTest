"""
client/ui/widgets/nav_bar.py

Header with a plain back arrow at top left. Holding the hardware button
does the same thing; this is just the touch equivalent.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget


class NavBar(QWidget):
    def __init__(self, title: str, on_back, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 10)
        layout.setSpacing(10)

        self.btn_back = QPushButton("\u2190", self)
        self.btn_back.setObjectName("flat")
        self.btn_back.setFixedWidth(60)
        self.btn_back.setToolTip("Inapoi (sau tine apasat butonul)")
        self.btn_back.clicked.connect(on_back)
        layout.addWidget(self.btn_back)

        self.title = QLabel(title, self)
        self.title.setObjectName("screenTitle")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title, 1)

        # Balances the arrow so the title stays optically centred.
        self.slot = QWidget(self)
        self.slot_layout = QHBoxLayout(self.slot)
        self.slot_layout.setContentsMargins(0, 0, 0, 0)
        self.slot.setFixedWidth(60)
        layout.addWidget(self.slot)

    def set_title(self, text: str) -> None:
        self.title.setText(text)

    def add_action(self, button: QPushButton) -> None:
        self.slot.setFixedWidth(120)
        self.slot_layout.addWidget(button)
