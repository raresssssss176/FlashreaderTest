"""
client/ui/screens/settings_screen.py

Grouped into four sections: WPM, Animatii, Fonturi & Culori, Testare.
Back is the arrow at the top left, or holding the hardware button.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QCheckBox, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QScrollArea, QSlider, QVBoxLayout,
                             QWidget)

from client.ui.screens.base_screen import BaseScreen


class SettingsScreen(BaseScreen):
    title = "SETARI"

    def __init__(self, router):
        super().__init__(router)
        self.db = router.db

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        content = QWidget()
        self.form = QVBoxLayout(content)
        self.form.setSpacing(6)
        self.form.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(content)
        self.body.addWidget(scroll)

        self._build_wpm_group(content)
        self._build_animation_group(content)
        self._build_appearance_group(content)
        self._build_testing_group(content)

    # ------------------------------------------------------------- sections
    def _group(self, parent, text: str) -> None:
        label = QLabel(text, parent)
        label.setObjectName("groupTitle")
        self.form.addWidget(label)

    def _build_wpm_group(self, parent) -> None:
        self._group(parent, "WPM")

        self.wpm_label = QLabel("", parent)
        self.form.addWidget(self.wpm_label)
        self.wpm_slider = QSlider(Qt.Orientation.Horizontal, parent)
        self.wpm_slider.setRange(100, 900)
        self.wpm_slider.setSingleStep(10)
        self.wpm_slider.setPageStep(50)
        self.wpm_slider.valueChanged.connect(self._on_wpm_changed)
        self.form.addWidget(self.wpm_slider)

        hint = QLabel("Pe dispozitiv valoarea vine de la potentiometru.", parent)
        hint.setObjectName("hint")
        self.form.addWidget(hint)

        self.gain_label = QLabel("", parent)
        self.form.addWidget(self.gain_label)
        self.gain_slider = QSlider(Qt.Orientation.Horizontal, parent)
        self.gain_slider.setRange(0, 200)
        self.gain_slider.setSingleStep(10)
        self.gain_slider.valueChanged.connect(self._on_gain_changed)
        self.form.addWidget(self.gain_slider)

        gain_hint = QLabel(
            "Cat de mult conteaza instructiunile cartii. 0% = viteza constanta.",
            parent)
        gain_hint.setObjectName("hint")
        self.form.addWidget(gain_hint)

    def _build_animation_group(self, parent) -> None:
        self._group(parent, "ANIMATII")

        self.anim_cb = QCheckBox("Tranzitie la schimbarea cuvantului", parent)
        self.anim_cb.toggled.connect(
            lambda v: self.db.update_setting("animations", "true" if v else "false"))
        self.form.addWidget(self.anim_cb)

        anim_hint = QLabel(
            "Se dezactiveaza automat peste 330 WPM, unde oricum nu se mai vede.",
            parent)
        anim_hint.setObjectName("hint")
        self.form.addWidget(anim_hint)

        self.hud_cb = QCheckBox("Afiseaza WPM in timpul lecturii", parent)
        self.hud_cb.toggled.connect(
            lambda v: self.db.update_setting("show_hud", "true" if v else "false"))
        self.form.addWidget(self.hud_cb)

    def _build_appearance_group(self, parent) -> None:
        self._group(parent, "FONTURI & CULORI")

        self.font_label = QLabel("", parent)
        self.form.addWidget(self.font_label)
        self.font_slider = QSlider(Qt.Orientation.Horizontal, parent)
        self.font_slider.setRange(28, 110)
        self.font_slider.valueChanged.connect(self._on_font_changed)
        self.form.addWidget(self.font_slider)

        self.night_cb = QCheckBox("Mod noapte (alb pe negru)", parent)
        self.night_cb.toggled.connect(self._on_night_toggled)
        self.form.addWidget(self.night_cb)

        self.focus_cb = QCheckBox("Litera de focalizare rosie", parent)
        self.focus_cb.toggled.connect(
            lambda v: self.db.update_setting("focus_letter", "true" if v else "false"))
        self.form.addWidget(self.focus_cb)

    def _build_testing_group(self, parent) -> None:
        self._group(parent, "TESTARE")

        self.virtual_cb = QCheckBox("Butoane virtuale pe ecran (buton + potentiometru)", parent)
        self.virtual_cb.toggled.connect(self._on_virtual_toggled)
        self.form.addWidget(self.virtual_cb)

        self.gpio_cb = QCheckBox("Hardware fizic GPIO / MCP3008", parent)
        self.gpio_cb.toggled.connect(self._on_gpio_toggled)
        self.form.addWidget(self.gpio_cb)

        self.gpio_status = QLabel("", parent)
        self.gpio_status.setObjectName("hint")
        self.form.addWidget(self.gpio_status)

        self.eye_cb = QCheckBox("Camera / eye tracking", parent)
        self.eye_cb.toggled.connect(self._on_eye_toggled)
        self.form.addWidget(self.eye_cb)

        self.eye_status = QLabel("", parent)
        self.eye_status.setObjectName("hint")
        self.form.addWidget(self.eye_status)

        self.form.addWidget(QLabel("Adresa server:", parent))
        server_row = QHBoxLayout()
        self.server_edit = QLineEdit(parent)
        self.server_edit.setPlaceholderText("http://127.0.0.1:8000")
        server_row.addWidget(self.server_edit, 1)
        save_btn = QPushButton("SALVEAZA", parent)
        save_btn.setFixedWidth(130)
        save_btn.clicked.connect(self._save_server)
        server_row.addWidget(save_btn)
        self.form.addLayout(server_row)

        self.server_status = QLabel("", parent)
        self.server_status.setObjectName("hint")
        self.form.addWidget(self.server_status)

    # ------------------------------------------------------------- lifecycle
    def on_enter(self) -> None:
        self.wpm_slider.setValue(int(self.db.get_setting("base_wpm", "300")))
        self.gain_slider.setValue(int(float(self.db.get_setting("instruction_gain", "1.0")) * 100))
        self.font_slider.setValue(int(self.db.get_setting("font_size", "56")))
        self.night_cb.setChecked(self.db.get_setting("night_mode", "true") == "true")
        self.anim_cb.setChecked(self.db.get_setting("animations", "true") == "true")
        self.focus_cb.setChecked(self.db.get_setting("focus_letter", "true") == "true")
        self.hud_cb.setChecked(self.db.get_setting("show_hud", "true") == "true")
        self.virtual_cb.setChecked(self.db.get_setting("show_virtual_controls", "true") == "true")
        self.gpio_cb.setChecked(self.db.get_setting("gpio_enabled", "true") == "true")
        self.eye_cb.setChecked(self.db.get_setting("eye_tracking_enabled", "false") == "true")
        self.server_edit.setText(self.db.get_setting("server_url", "http://127.0.0.1:8000"))
        self._refresh_labels()
        self._refresh_status()

    def _refresh_labels(self) -> None:
        self.wpm_label.setText(f"Viteza de baza: {self.wpm_slider.value()} WPM")
        self.gain_label.setText(f"Asistenta la intelegere: {self.gain_slider.value()}%")
        self.font_label.setText(f"Marime text: {self.font_slider.value()} px")

    def _refresh_status(self) -> None:
        gpio = getattr(self.router, "gpio", None)
        if gpio is None:
            self.gpio_status.setText("GPIO: neinitializat")
        elif gpio.available:
            self.gpio_status.setText("GPIO: conectat")
        else:
            self.gpio_status.setText("GPIO: indisponibil (nu ruleaza pe Raspberry Pi)")

        if self.eye_cb.isChecked():
            self.eye_status.setText(
                "Camera activa dupa repornirea aplicatiei (necesita opencv + mediapipe).")
        else:
            self.eye_status.setText("Camera oprita - penalizarea pentru ochi ramane 0.")

    # ---------------------------------------------------------------- slots
    def _on_wpm_changed(self, value: int) -> None:
        self.db.update_setting("base_wpm", str(value))
        self.router.reader_screen.set_base_wpm(value)
        self._refresh_labels()

    def _on_gain_changed(self, value: int) -> None:
        self.db.update_setting("instruction_gain", str(value / 100.0))
        self.router.reader_screen.wpm.instruction_gain = value / 100.0
        self._refresh_labels()

    def _on_font_changed(self, value: int) -> None:
        self.db.update_setting("font_size", str(value))
        self._refresh_labels()

    def _on_night_toggled(self, checked: bool) -> None:
        self.db.update_setting("night_mode", "true" if checked else "false")
        self.router.apply_theme()

    def _on_virtual_toggled(self, checked: bool) -> None:
        self.db.update_setting("show_virtual_controls", "true" if checked else "false")
        self.router.virtual_controls.setVisible(checked)

    def _on_gpio_toggled(self, checked: bool) -> None:
        self.db.update_setting("gpio_enabled", "true" if checked else "false")
        self._refresh_status()

    def _on_eye_toggled(self, checked: bool) -> None:
        self.db.update_setting("eye_tracking_enabled", "true" if checked else "false")
        if not checked:
            self.router.reader_screen.wpm.set_eye_penalty(0)
        self._refresh_status()

    def _save_server(self) -> None:
        url = self.server_edit.text().strip() or "http://127.0.0.1:8000"
        self.db.update_setting("server_url", url)
        self.server_status.setText(f"Salvat: {url}")

    def hw_wpm_delta(self, delta: int) -> None:
        widget = self.focusWidget()
        if isinstance(widget, QSlider):
            widget.setValue(widget.value() + (10 if delta > 0 else -10))
        else:
            super().hw_wpm_delta(delta)
