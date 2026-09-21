"""
client/ui/screens/home_screen.py

Laid out from the paper sketch: a gear at the top right, three stacked
buttons in the middle with room to breathe between them, and the wheel
or potentiometer moving the selection up and down. Space selects.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton

from client.ui.screens.base_screen import BaseScreen

BUTTON_HEIGHT = 62
BUTTON_WIDTH = 330
BUTTON_GAP = 26


class HomeScreen(BaseScreen):
    show_nav_bar = False

    def __init__(self, router):
        super().__init__(router)
        self.db = router.db

        # ---- top row: gear only ------------------------------------------
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.addStretch(1)

        self.btn_settings = QPushButton("\u2699", self)
        self.btn_settings.setObjectName("icon")
        self.btn_settings.setFixedSize(52, 46)
        self.btn_settings.setToolTip("Setari")
        self.btn_settings.clicked.connect(lambda: self.router.navigate_to(3))
        top.addWidget(self.btn_settings)
        self.body.addLayout(top)

        self.body.addStretch(1)

        # ---- centre stack --------------------------------------------------
        self.btn_continue = QPushButton("CONTINUA", self)
        self.btn_continue.clicked.connect(self._continue_reading)

        self.btn_library = QPushButton("BIBLIOTECA", self)
        self.btn_library.clicked.connect(lambda: self.router.navigate_to(1))

        self.btn_store = QPushButton("MAGAZIN", self)
        self.btn_store.clicked.connect(lambda: self.router.navigate_to(2))

        for btn in (self.btn_continue, self.btn_library, self.btn_store):
            btn.setFixedHeight(BUTTON_HEIGHT)
            btn.setMinimumWidth(BUTTON_WIDTH)
            row = QHBoxLayout()
            row.addStretch(1)
            row.addWidget(btn)
            row.addStretch(1)
            self.body.addLayout(row)
            self.body.addSpacing(BUTTON_GAP)

        self.body.addStretch(1)

        # ---- footer --------------------------------------------------------
        self.status = QLabel("", self)
        self.status.setObjectName("hint")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body.addWidget(self.status)

        hint = QLabel("rotita / potentiometru = sus-jos      SPATIU = selecteaza", self)
        hint.setObjectName("hint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body.addWidget(hint)

    def on_enter(self) -> None:
        book = self.db.get_last_read_book()
        if book:
            self.btn_continue.setEnabled(True)
            self.btn_continue.setText("CONTINUA")
            self.status.setText(
                f"{book['title']}  -  {book['progress_percentage']:.0f}%")
        else:
            self.btn_continue.setEnabled(False)
            self.btn_continue.setText("CONTINUA")
            self.status.setText("nicio carte inceputa")

        wpm = self.db.get_setting("base_wpm", "300")
        count = len(self.db.get_library_books())
        self.status.setText(self.status.text() + f"      {count} carti      {wpm} WPM")

    def focus_first(self) -> None:
        """Start on the first menu entry, not on the gear."""
        if self.btn_continue.isEnabled():
            self.btn_continue.setFocus()
        else:
            self.btn_library.setFocus()

    def _continue_reading(self) -> None:
        book = self.db.get_last_read_book()
        if book:
            self.router.open_book(book["id"])
