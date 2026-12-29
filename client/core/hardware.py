"""FlashReader: Raspberry Pi 4, BCM numbering. Keep SPI0 disabled on 7/8."""
import logging
from PyQt6.QtCore import QObject, QTimer, pyqtSignal

CLK, DT, SW = 25, 8, 7
DIRECTION = 1  # -1 for reversed rotation

HOLD_MS = 600  # press longer than this and it counts as a hold


class HardwareBus(QObject):
    """Every physical (or simulated) input lands here."""

    rotated = pyqtSignal(int)
    select = pyqtSignal()           # short press
    back = pyqtSignal()             # long press / hold
    wpm_delta = pyqtSignal(int)     # relative WPM change (mouse wheel)
    wpm_absolute = pyqtSignal(int)  # absolute WPM (potentiometer position)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hold_timer = QTimer(self)
        self._hold_timer.setSingleShot(True)
        self._hold_timer.timeout.connect(self._on_hold)
        self._hold_fired = False

    # Called on button-down / button-up, whether from GPIO or a virtual button
    def press_started(self) -> None:
        self._hold_fired = False
        self._hold_timer.start(HOLD_MS)

    def press_released(self) -> None:
        self._hold_timer.stop()
        if not self._hold_fired:
            self.select.emit()

    def _on_hold(self) -> None:
        self._hold_fired = True
        self.back.emit()


class GpioAdapter(QObject):
    """GPIO Zero decodes quadrature. Only the Qt thread handles UI timers."""

    def __init__(self, bus, parent=None):
        super().__init__(parent)
        self.bus = bus
        self.available = False
        self.encoder = self.button = None
        self.poll = QTimer(self)
        self.poll.timeout.connect(self._sample)
        self.down = False
        self.stable = 0
        try:
            from gpiozero import RotaryEncoder, Button
            self.encoder = RotaryEncoder(CLK, DT, max_steps=0)
            self.button = Button(SW, pull_up=True)
            self.last = self.encoder.steps
            self.available = True
            self.poll.start(10)
        except Exception as exc:
            self.close()
            logging.warning("FlashReader GPIO: %s", exc)

    def _sample(self):
        steps = self.encoder.steps
        delta = (steps - self.last) * DIRECTION
        self.last = steps
        if delta:
            self.bus.rotated.emit(delta)
        pressed = self.button.is_pressed
        self.stable = self.stable + 1 if pressed != self.down else 0
        if self.stable >= 3:
            self.stable = 0
            self.down = pressed
            if pressed:
                self.bus.press_started()
            else:
                self.bus.press_released()

    def close(self):
        self.poll.stop()
        self.available = False
        for device in (self.button, self.encoder):
            if device is not None:
                device.close()
        self.button = self.encoder = None

