"""Run from the repository root with the main app stopped."""
from PyQt6.QtCore import QCoreApplication, QTimer
from client.core.hardware import HardwareBus, GpioAdapter
import signal
app = QCoreApplication([])
bus = HardwareBus()
gpio = GpioAdapter(bus)
if not gpio.available:
    raise SystemExit("GPIO indisponibil. Verifica mesajul de mai sus.")
bus.rotated.connect(lambda n: print("Pasi:", n, flush=True))
bus.select.connect(lambda: print("SELECT", flush=True))
bus.back.connect(lambda: print("BACK", flush=True))
signal.signal(signal.SIGINT, lambda *_: app.quit())
print("Roteste si apasa. Ctrl+C pentru iesire.")
try:
    app.exec()
finally:
    gpio.close()
