"""
client/ui/navigation.py

Stacked router. Owns the screen stack, the navigation history and the
hardware bus, and keeps the virtual control strip pinned at the bottom.
"""

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QMessageBox, QAbstractButton, QSlider, QScrollArea, QApplication, QStackedWidget, QVBoxLayout, QWidget

from client.core.hardware import HardwareBus
from client.db.database import LocalDatabase
from client.ui.screens.home_screen import HomeScreen
from client.ui.screens.library_screen import LibraryScreen
from client.ui.screens.reader_screen import ReaderScreen
from client.ui.screens.settings_screen import SettingsScreen
from client.ui.screens.store_screen import StoreScreen
from client.ui.widgets.virtual_controls import VirtualControls

HOME, LIBRARY, STORE, SETTINGS, READER = 0, 1, 2, 3, 4


class NavigationRouter(QWidget):
    def __init__(self, bus: HardwareBus = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("FlashReader")
        self.db = LocalDatabase()
        self.bus = bus or HardwareBus(self)

        self.stack = QStackedWidget(self)

        self.home_screen = HomeScreen(self)
        self.library_screen = LibraryScreen(self)
        self.store_screen = StoreScreen(self)
        self.settings_screen = SettingsScreen(self)
        self.reader_screen = ReaderScreen(self)

        for screen in (self.home_screen, self.library_screen, self.store_screen,
                       self.settings_screen, self.reader_screen):
            self.stack.addWidget(screen)

        self.virtual_controls = VirtualControls(self.bus, self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.stack, 1)
        layout.addWidget(self.virtual_controls)

        show_virtual = self.db.get_setting("show_virtual_controls", "true") == "true"
        self.virtual_controls.setVisible(show_virtual)

        # Physical controls -> whatever screen is on top
        self.editing = None
        self.bus.rotated.connect(self._rotate)
        QApplication.instance().focusChanged.connect(self._focus_changed)
        self.bus.select.connect(self._on_select)
        self.bus.back.connect(self.go_back)
        self.bus.wpm_delta.connect(self._on_wpm_delta)
        self.bus.wpm_absolute.connect(self._on_wpm_absolute)

        # Set by main.py once the GPIO driver has been probed.
        self.gpio = None

        self._history = []
        self.stack.setCurrentIndex(HOME)
        self.home_screen.on_enter()
        self.setStyleSheet("QSlider:focus, QCheckBox:focus { border: 2px solid #00aaff; }")
        QTimer.singleShot(0, self.home_screen.focus_first)

    # ------------------------------------------------------------ navigation
    def current_screen(self):
        return self.stack.currentWidget()

    def navigate_to(self, index: int, remember: bool = True) -> None:
        current = self.stack.currentIndex()
        if index == current:
            return

        self._stop_edit()
        self.current_screen().on_leave()
        if remember:
            self._history.append(current)

        self.stack.setCurrentIndex(index)
        screen = self.current_screen()
        screen.on_enter()
        screen.focus_first()

    def go_back(self) -> None:
        """Touch BACK button and the physical hold both land here."""
        modal = QApplication.activeModalWidget()
        if modal is not None:
            modal.reject()
            return
        if not self._history:
            if self.stack.currentIndex() != HOME:
                self.navigate_to(HOME, remember=False)
            return

        self._stop_edit()
        self.current_screen().on_leave()
        previous = self._history.pop()
        self.stack.setCurrentIndex(previous)
        screen = self.current_screen()
        screen.on_enter()
        screen.focus_first()

    def go_home(self) -> None:
        self._history.clear()
        self.navigate_to(HOME, remember=False)

    # -------------------------------------------------------------- hardware
    def _on_select(self) -> None:
        modal = QApplication.activeModalWidget()
        if modal is not None:
            if isinstance(modal, QMessageBox) and isinstance(modal.focusWidget(), QAbstractButton):
                modal.focusWidget().click()
            return
        widget = self.current_screen().focusWidget()
        if self.stack.currentIndex() == READER:
            self.current_screen().hw_select()
        elif isinstance(widget, QSlider):
            if self.editing is widget:
                self._stop_edit()
            else:
                self._stop_edit()
                self.editing = widget
                self.previous_style = widget.styleSheet()
                widget.setStyleSheet("QSlider { border: 2px solid #ff9800; }")
        elif isinstance(widget, QAbstractButton):
            widget.click()
        else:
            self.current_screen().focus_first()

    def _stop_edit(self):
        if self.editing is not None:
            slider, self.editing = self.editing, None
            slider.setStyleSheet(self.previous_style)

    def _focus_changed(self, old, new):
        if self.editing is not None and new is not self.editing:
            self._stop_edit()

    def _rotate(self, steps):
        modal = QApplication.activeModalWidget()
        if isinstance(modal, QMessageBox):
            buttons = [b for b in modal.buttons() if b.isEnabled() and b.isVisible()]
            if buttons:
                i = buttons.index(modal.focusWidget()) if modal.focusWidget() in buttons else 0
                buttons[(i + steps) % len(buttons)].setFocus()
            return
        if not steps or modal is not None:
            return
        screen = self.current_screen()
        if self.stack.currentIndex() == READER:
            screen.hw_wpm_delta(10 * steps)
            return
        if self.editing is not None:
            slider = self.editing
            slider.setValue(slider.value() + steps * slider.singleStep())
            return
        controls = [w for w in screen.findChildren(QWidget)
                    if isinstance(w, (QAbstractButton, QSlider))
                    and w.isVisible() and w.isEnabled()
                    and w.focusPolicy() != Qt.FocusPolicy.NoFocus]
        if not controls:
            return
        # Use screen coordinates so dynamically created list rows stay ordered.
        controls.sort(key=lambda w: (w.mapTo(screen, w.rect().center()).y(),
                                     w.mapTo(screen, w.rect().center()).x()))
        current = screen.focusWidget()
        index = controls.index(current) if current in controls else (-1 if steps > 0 else 0)
        target = controls[(index + steps) % len(controls)]
        target.setFocus(Qt.FocusReason.TabFocusReason)
        for area in screen.findChildren(QScrollArea):
            if area.widget() and area.widget().isAncestorOf(target):
                area.ensureWidgetVisible(target, 10, 10)
                break

    def _on_wpm_delta(self, delta: int) -> None:
        self.current_screen().hw_wpm_delta(delta)

    def _on_wpm_absolute(self, wpm: int) -> None:
        """Potentiometer reports an absolute position, not a delta."""
        self.db.update_setting("base_wpm", str(wpm))
        if self.stack.currentIndex() == READER:
            self.reader_screen.set_base_wpm(wpm)

    # ---------------------------------------------------------------- extras
    def open_book(self, book_id: str) -> bool:
        """Used by Home (continue) and Library (pick a title)."""
        result = self.db.get_book_payload(book_id)
        book_meta, tokens = result
        if not book_meta or not tokens:
            return False
        self.reader_screen.load_book(book_meta, tokens)
        self.navigate_to(READER)
        return True

    def apply_theme(self) -> None:
        from client.ui.theme import stylesheet
        night = self.db.get_setting("night_mode", "true") == "true"
        app = self.window()
        app.setStyleSheet(stylesheet(night))

    def keyPressEvent(self, event):
        """Keyboard shortcuts so the device is testable on a laptop."""
        key = event.key()
        if key == Qt.Key.Key_Escape:
            self.go_back()
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            # SPATIU on the sketch: activates the highlighted entry.
            self._on_select()
        elif key == Qt.Key.Key_Up:
            self._on_wpm_delta(10)
        elif key == Qt.Key.Key_Down:
            self._on_wpm_delta(-10)
        else:
            super().keyPressEvent(event)

