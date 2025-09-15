from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QCheckBox, QComboBox, QLabel, QTabWidget,
    QDoubleSpinBox, QSpinBox, QListWidget, QListWidgetItem,
    QPushButton, QTextEdit, QGridLayout, QMessageBox, QInputDialog
)
from PySide6.QtCore import Signal, Qt
from ui_tools import ColorPickerWithInput, FontComboBox, RainbowColorWidget


class SlideItem:
    """Representa una lámina individual del hero"""

    def __init__(self, name="Lámina 1"):
        self.name = name
        self.data = {
            "content": {
                "eyebrows": "",
                "title": "Título de la lámina",
                "text": "Texto descriptivo de la lámina"
            },
            "background": {
                "type": "color",  # "color", "gradient", "image"
                "color_primary": "#007bff",
                "color_secondary": "#0056b3",
                "image_url": "",
                "overlay_enabled": False,
                "overlay_opacity": 0.5
            },
            "buttons": [
                {
                    "text": "",
                    "link": "",
                    "style": "primary"
                },
                {
                    "text": "",
                    "link": "",
                    "style": "secondary"
                },
                {
                    "text": "",
                    "link": "",
                    "style": "outline-primary"
                }
            ]
        }


class HeroConfigPanel(QWidget):
    """Panel de configuración del hero"""

    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)
    # Signal específico para cambios de color
    color_changed = Signal(str, str)

    def __init__(self, active_cdns=None, parent=None):
        super().__init__(parent)

        # CDNs activos para fuentes
        self.active_cdns = active_cdns or {}

        # Mapeo de colores locales del hero a colores globales
        self.color_mapping = {
            "eyebrow_color": "hero_eyebrow"
        }

        # Datos de configuración del hero
        self.config_data = {
            "enabled": True,
            "basic": {
                "eyebrow_rainbow": False,
                "eyebrow_color": "#6c757d",
                "title_font": "system-ui, sans-serif",
                "text_font": "system-ui, sans-serif",
                "carousel": {
                    "autoplay": True,
                    "autoplay_interval": 5000,
                    "transition_speed": 500,
                    "show_indicators": True,
                    "show_controls": True
                }
            },
            "slides": []
        }

        # Lista de láminas
        self.slides = [SlideItem("Lámina 1")]  # Comenzar con una lámina por defecto

        # Referencias a widgets
        self.slides_list = None
        self.slide_editor_tabs = None
        self.current_slide_index = 0

        # Referencias a controles del editor de lámina
        self.slide_controls = {}

        # Referencias a color pickers
        self.color_pickers = {}

        self.setup_ui()
        self.connect_signals()
        self.update_slides_list()
        self.update_slide_editor()

    def setup_ui(self):
        """Configurar la interfaz"""
        layout = QVBoxLayout(self)

        # Checkbox principal para activar/desactivar
        self.enabled_checkbox = QCheckBox("Activar Hero")
        self.enabled_checkbox.setChecked(self.config_data["enabled"])
        layout.addWidget(self.enabled_checkbox)

        # Tabs de configuración
        self.tabs = QTabWidget()
        self.tabs.setEnabled(self.config_data["enabled"])
        layout.addWidget(self.tabs)

        # Crear tabs
        self.tabs.addTab(self.create_basic_tab(), "Básico")
        self.tabs.addTab(self.create_slides_tab(), "Láminas")

    def create_basic_tab(self):
        """Tab de configuración básica"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Configuración de eyebrows
        eyebrow_group = QGroupBox("Eyebrows")
        eyebrow_layout = QFormLayout(eyebrow_group)

        self.eyebrow_color_widget = RainbowColorWidget(self.config_data["basic"]["eyebrow_color"])
        self.eyebrow_color_widget.set_rainbow_enabled(self.config_data["basic"]["eyebrow_rainbow"])
        # Conectar al handler de color específico
        self.eyebrow_color_widget.color_changed.connect(lambda color: self.on_hero_color_changed("eyebrow_color", color))
        self.color_pickers["eyebrow_color"] = self.eyebrow_color_widget
        eyebrow_layout.addRow("Color:", self.eyebrow_color_widget)

        layout.addWidget(eyebrow_group)

        # Configuración de fuentes
        fonts_group = QGroupBox("Fuentes")
        fonts_layout = QFormLayout(fonts_group)

        # Fuente del título
        active_fonts = [key for key, data in self.active_cdns.items()
                       if data.get("enabled") and "fonts" in key]
        self.title_font_combo = FontComboBox(active_fonts)
        self.title_font_combo.set_font_family(self.config_data["basic"]["title_font"])
        fonts_layout.addRow("Fuente del título:", self.title_font_combo)

        # Fuente del texto
        self.text_font_combo = FontComboBox(active_fonts)
        self.text_font_combo.set_font_family(self.config_data["basic"]["text_font"])
        fonts_layout.addRow("Fuente del texto:", self.text_font_combo)

        layout.addWidget(fonts_group)

        # Configuración del carousel
        carousel_group = QGroupBox("Configuración del Carousel")
        carousel_layout = QFormLayout(carousel_group)

        # Autoplay
        self.autoplay_checkbox = QCheckBox("Reproducción automática")
        self.autoplay_checkbox.setChecked(self.config_data["basic"]["carousel"]["autoplay"])
        carousel_layout.addRow("", self.autoplay_checkbox)

        # Intervalo de autoplay
        self.autoplay_interval_spin = QSpinBox()
        self.autoplay_interval_spin.setRange(1000, 30000)
        self.autoplay_interval_spin.setSingleStep(500)
        self.autoplay_interval_spin.setSuffix(" ms")
        self.autoplay_interval_spin.setValue(self.config_data["basic"]["carousel"]["autoplay_interval"])
        self.autoplay_interval_spin.setEnabled(self.config_data["basic"]["carousel"]["autoplay"])
        carousel_layout.addRow("Intervalo:", self.autoplay_interval_spin)

        # Velocidad de transición
        self.transition_speed_spin = QSpinBox()
        self.transition_speed_spin.setRange(100, 2000)
        self.transition_speed_spin.setSingleStep(100)
        self.transition_speed_spin.setSuffix(" ms")
        self.transition_speed_spin.setValue(self.config_data["basic"]["carousel"]["transition_speed"])
        carousel_layout.addRow("Velocidad transición:", self.transition_speed_spin)

        # Indicadores
        self.indicators_checkbox = QCheckBox("Mostrar indicadores (puntos)")
        self.indicators_checkbox.setChecked(self.config_data["basic"]["carousel"]["show_indicators"])
        carousel_layout.addRow("", self.indicators_checkbox)

        # Controles de navegación
        self.controls_checkbox = QCheckBox("Mostrar controles (flechas)")
        self.controls_checkbox.setChecked(self.config_data["basic"]["carousel"]["show_controls"])
        carousel_layout.addRow("", self.controls_checkbox)

        layout.addWidget(carousel_group)
        layout.addStretch()

        return tab

    def create_slides_tab(self):
        """Tab de gestión de láminas"""
        tab = QWidget()
        layout = QHBoxLayout(tab)

        # Panel izquierdo: Gestión de láminas
        left_panel = QGroupBox("Gestión de Láminas")
        left_layout = QVBoxLayout(left_panel)

        # Lista de láminas
        self.slides_list = QListWidget()
        self.slides_list.setMaximumWidth(200)
        left_layout.addWidget(self.slides_list)

        # Botones de control
        buttons_layout = QGridLayout()

        self.add_slide_btn = QPushButton("Agregar")
        self.delete_slide_btn = QPushButton("Eliminar")
        self.duplicate_slide_btn = QPushButton("Duplicar")
        self.move_up_btn = QPushButton("↑ Subir")
        self.move_down_btn = QPushButton("↓ Bajar")

        buttons_layout.addWidget(self.add_slide_btn, 0, 0)
        buttons_layout.addWidget(self.delete_slide_btn, 0, 1)
        buttons_layout.addWidget(self.duplicate_slide_btn, 1, 0)
        buttons_layout.addWidget(self.move_up_btn, 1, 1)
        buttons_layout.addWidget(self.move_down_btn, 2, 0)

        left_layout.addLayout(buttons_layout)
        layout.addWidget(left_panel)

        # Panel derecho: Editor de lámina
        right_panel = QGroupBox("Editor de Lámina")
        right_layout = QVBoxLayout(right_panel)

        # Tabs del editor de lámina
        self.slide_editor_tabs = QTabWidget()
        right_layout.addWidget(self.slide_editor_tabs)

        # Crear tabs del editor
        self.slide_editor_tabs.addTab(self.create_content_tab(), "Contenido")
        self.slide_editor_tabs.addTab(self.create_background_tab(), "Fondo")
        self.slide_editor_tabs.addTab(self.create_buttons_tab(), "Botones")

        layout.addWidget(right_panel)

        return tab

    def create_content_tab(self):
        """Tab de contenido de la lámina"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Eyebrows
        self.eyebrows_input = QLineEdit()
        self.eyebrows_input.setPlaceholderText("Eyebrow 1, Eyebrow 2, Eyebrow 3")
        layout.addRow("Eyebrow(s):", self.eyebrows_input)

        # Título
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Título principal de la lámina")
        layout.addRow("Título:", self.title_input)

        # Texto
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Texto descriptivo de la lámina")
        self.text_input.setMaximumHeight(100)
        layout.addRow("Texto:", self.text_input)

        return tab

    def create_background_tab(self):
        """Tab de configuración de fondo"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Tipo de fondo
        self.background_type_combo = QComboBox()
        self.background_type_combo.addItem("Color sólido", "color")
        self.background_type_combo.addItem("Gradiente", "gradient")
        self.background_type_combo.addItem("Imagen", "image")
        layout.addRow("Tipo de fondo:", self.background_type_combo)

        # Color primario/inicio
        self.color_primary_picker = ColorPickerWithInput("#007bff")
        layout.addRow("Color primario:", self.color_primary_picker)

        # Color secundario/final
        self.color_secondary_picker = ColorPickerWithInput("#0056b3")
        layout.addRow("Color final:", self.color_secondary_picker)

        # URL de imagen
        self.image_url_input = QLineEdit()
        self.image_url_input.setPlaceholderText("https://ejemplo.com/imagen.jpg")
        layout.addRow("URL de imagen:", self.image_url_input)

        # Overlay translúcido
        self.overlay_checkbox = QCheckBox("Overlay translúcido")
        layout.addRow("", self.overlay_checkbox)

        # Opacidad del overlay
        self.overlay_opacity_spin = QDoubleSpinBox()
        self.overlay_opacity_spin.setRange(0.0, 1.0)
        self.overlay_opacity_spin.setSingleStep(0.1)
        self.overlay_opacity_spin.setDecimals(1)
        self.overlay_opacity_spin.setValue(0.5)
        layout.addRow("Opacidad overlay:", self.overlay_opacity_spin)

        return tab

    def create_buttons_tab(self):
        """Tab de configuración de botones"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Crear tres grupos de botones
        self.button_groups = []
        button_styles = ["primary", "secondary", "outline-primary"]
        button_labels = ["Botón Principal", "Botón Secundario", "Botón Terciario"]

        for i, (label, default_style) in enumerate(zip(button_labels, button_styles)):
            group = QGroupBox(label)
            group_layout = QFormLayout(group)

            # Texto del botón
            text_input = QLineEdit()
            text_input.setPlaceholderText(f"Texto del {label.lower()}")
            group_layout.addRow("Texto:", text_input)

            # Enlace
            link_input = QLineEdit()
            link_input.setPlaceholderText("https://ejemplo.com")
            group_layout.addRow("Enlace:", link_input)

            # Estilo
            style_combo = QComboBox()
            style_combo.addItems([
                "primary", "secondary", "success", "danger", "warning", "info",
                "outline-primary", "outline-secondary", "outline-success",
                "outline-danger", "outline-warning", "outline-info"
            ])
            style_combo.setCurrentText(default_style)
            group_layout.addRow("Estilo:", style_combo)

            # Guardar referencias
            self.button_groups.append({
                "text": text_input,
                "link": link_input,
                "style": style_combo
            })

            layout.addWidget(group)

        layout.addStretch()
        return tab

    def connect_signals(self):
        """Conectar signals de cambios"""
        # Checkbox principal
        self.enabled_checkbox.toggled.connect(self.on_enabled_changed)

        # Tab básico
        self.eyebrow_color_widget.rainbow_changed.connect(self.on_config_changed)
        # color_changed ya está conectado en create_basic_tab
        self.title_font_combo.currentTextChanged.connect(self.on_config_changed)
        self.text_font_combo.currentTextChanged.connect(self.on_config_changed)

        # Carousel
        self.autoplay_checkbox.toggled.connect(self.on_autoplay_changed)
        self.autoplay_interval_spin.valueChanged.connect(self.on_config_changed)
        self.transition_speed_spin.valueChanged.connect(self.on_config_changed)
        self.indicators_checkbox.toggled.connect(self.on_config_changed)
        self.controls_checkbox.toggled.connect(self.on_config_changed)

        # Gestión de láminas
        self.add_slide_btn.clicked.connect(self.add_slide)
        self.delete_slide_btn.clicked.connect(self.delete_slide)
        self.duplicate_slide_btn.clicked.connect(self.duplicate_slide)
        self.move_up_btn.clicked.connect(self.move_slide_up)
        self.move_down_btn.clicked.connect(self.move_slide_down)
        self.slides_list.currentRowChanged.connect(self.on_slide_selection_changed)

        # Editor de lámina - Contenido
        self.eyebrows_input.textChanged.connect(self.on_slide_content_changed)
        self.title_input.textChanged.connect(self.on_slide_content_changed)
        self.text_input.textChanged.connect(self.on_slide_content_changed)
        self.background_type_combo.currentTextChanged.connect(self.on_background_type_changed)
        self.color_primary_picker.color_changed.connect(self.on_slide_content_changed)
        self.color_secondary_picker.color_changed.connect(self.on_slide_content_changed)
        self.image_url_input.textChanged.connect(self.on_slide_content_changed)
        self.overlay_checkbox.toggled.connect(self.on_overlay_changed)
        self.overlay_opacity_spin.valueChanged.connect(self.on_slide_content_changed)

        for button_controls in self.button_groups:
            button_controls["text"].textChanged.connect(self.on_slide_content_changed)
            button_controls["link"].textChanged.connect(self.on_slide_content_changed)
            button_controls["style"].currentTextChanged.connect(self.on_slide_content_changed)

    def on_hero_color_changed(self, local_color_key, new_color):
        """Handler cuando cambia un color específico del hero"""
        # Actualizar config local
        self.config_data["basic"][local_color_key] = new_color

        # Obtener la clave global correspondiente
        if local_color_key in self.color_mapping:
            global_color_key = self.color_mapping[local_color_key]
            # Emitir signal para sincronizar con general_config
            self.color_changed.emit(global_color_key, new_color)

        # Emitir cambio de configuración
        self.on_config_changed()

    def initialize_colors_from_general(self, general_colors):
        """Inicializar colores del hero desde general_config al inicio"""
        for local_key, global_key in self.color_mapping.items():
            if global_key in general_colors:
                color_value = general_colors[global_key]
                self.config_data["basic"][local_key] = color_value

                # Actualizar UI si ya existe el picker
                if local_key in self.color_pickers:
                    picker = self.color_pickers[local_key]
                    picker.set_color(color_value)

    def receive_color_from_general(self, global_color_key, new_color):
        """Recibir cambio de color desde general_config"""
        # Mapeo inverso para encontrar la clave local
        local_color_key = None
        for local_key, global_key in self.color_mapping.items():
            if global_key == global_color_key:
                local_color_key = local_key
                break

        if local_color_key and local_color_key in self.color_pickers:
            # Actualizar config local
            self.config_data["basic"][local_color_key] = new_color

            # Actualizar UI sin emitir signals (evitar bucle)
            picker = self.color_pickers[local_color_key]
            picker.color_changed.disconnect()
            picker.set_color(new_color)
            # Reconectar con el handler correcto
            picker.color_changed.connect(lambda color, key=local_color_key: self.on_hero_color_changed(key, color))

            # Solo emitir config_changed, no color_changed para evitar bucle
            self.config_changed.emit(self.config_data)

    def on_slide_content_changed(self):
        """Handler cuando cambia el contenido de la lámina actual"""
        if not self.slides or self.current_slide_index >= len(self.slides):
            return

        current_slide = self.slides[self.current_slide_index]

        # Actualizar datos de contenido
        current_slide.data["content"]["eyebrows"] = self.eyebrows_input.text()
        current_slide.data["content"]["title"] = self.title_input.text()
        current_slide.data["content"]["text"] = self.text_input.toPlainText()

        # Actualizar datos de fondo
        current_slide.data["background"]["type"] = self.background_type_combo.currentText()
        current_slide.data["background"]["color_primary"] = self.color_primary_picker.get_color()
        current_slide.data["background"]["color_secondary"] = self.color_secondary_picker.get_color()
        current_slide.data["background"]["image_url"] = self.image_url_input.text()
        current_slide.data["background"]["overlay_enabled"] = self.overlay_checkbox.isChecked()
        current_slide.data["background"]["overlay_opacity"] = self.overlay_opacity_spin.value()

        # Actualizar datos de botones
        for i, button_controls in enumerate(self.button_groups):
            current_slide.data["buttons"][i]["text"] = button_controls["text"].text()
            current_slide.data["buttons"][i]["link"] = button_controls["link"].text()
            current_slide.data["buttons"][i]["style"] = button_controls["style"].currentText()

        self.on_config_changed()

        # Actualizar lista si cambió el título
        self.update_slides_list()

    def on_config_changed(self):
        """Handler cuando cambia alguna configuración"""
        self.update_config_data()
        self.config_changed.emit(self.config_data)

    def update_config_data(self):
        """Actualizar los datos de configuración desde la UI"""
        # Básico
        self.config_data["basic"]["eyebrow_rainbow"] = self.eyebrow_color_widget.is_rainbow_enabled()
        self.config_data["basic"]["eyebrow_color"] = self.eyebrow_color_widget.get_color()
        self.config_data["basic"]["title_font"] = self.title_font_combo.get_font_family()
        self.config_data["basic"]["text_font"] = self.text_font_combo.get_font_family()

        # Carousel
        self.config_data["basic"]["carousel"]["autoplay"] = self.autoplay_checkbox.isChecked()
        self.config_data["basic"]["carousel"]["autoplay_interval"] = self.autoplay_interval_spin.value()
        self.config_data["basic"]["carousel"]["transition_speed"] = self.transition_speed_spin.value()
        self.config_data["basic"]["carousel"]["show_indicators"] = self.indicators_checkbox.isChecked()
        self.config_data["basic"]["carousel"]["show_controls"] = self.controls_checkbox.isChecked()

        # Láminas
        self.config_data["slides"] = []
        for slide in self.slides:
            self.config_data["slides"].append({
                "name": slide.name,
                "data": slide.data
            })

    def get_config_data(self):
        """Obtener los datos de configuración actuales"""
        self.update_config_data()
        return self.config_data

    def set_config_data(self, config_data):
        """Establecer datos de configuración"""
        self.config_data = config_data
        # Aquí podrías actualizar la UI si es necesario

    def update_active_cdns(self, active_cdns):
        """Actualizar CDNs activos y regenerar combos de fuentes"""
        self.active_cdns = active_cdns
        if hasattr(self, 'title_font_combo') and hasattr(self, 'text_font_combo'):
            active_fonts = [key for key, data in active_cdns.items()
                           if data.get("enabled") and "fonts" in key]
            self.title_font_combo.update_active_fonts(active_fonts)
            self.text_font_combo.update_active_fonts(active_fonts)

        # Editor de lámina - Fondo
        self.background_type_combo.currentTextChanged.connect(self.on_background_type_changed)
        self.color_primary_picker.color_changed.connect(self.on_slide_content_changed)
        self.color_secondary_picker.color_changed.connect(self.on_slide_content_changed)
        self.image_url_input.textChanged.connect(self.on_slide_content_changed)
        self.overlay_checkbox.toggled.connect(self.on_overlay_changed)
        self.overlay_opacity_spin.valueChanged.connect(self.on_slide_content_changed)

        # Editor de lámina - Botones
        for button_controls in self.button_groups:
            button_controls["text"].textChanged.connect(self.on_slide_content_changed)
            button_controls["link"].textChanged.connect(self.on_slide_content_changed)
            button_controls["style"].currentTextChanged.connect(self.on_slide_content_changed)

    def on_enabled_changed(self, enabled):
        """Handler cuando se activa/desactiva el hero"""
        self.config_data["enabled"] = enabled
        self.tabs.setEnabled(enabled)
        self.on_config_changed()

    def on_autoplay_changed(self, enabled):
        """Handler cuando cambia el autoplay"""
        self.autoplay_interval_spin.setEnabled(enabled)
        self.on_config_changed()

    def on_background_type_changed(self, bg_type_display):
        """Handler cuando cambia el tipo de fondo"""
        # Obtener el valor real (no el texto mostrado)
        bg_type = self.background_type_combo.currentData()
        if not bg_type:  # Fallback si no hay data
            bg_type = bg_type_display.lower().replace("ó", "o").replace(" ", "")
            if bg_type == "colorsolido":
                bg_type = "color"
            elif bg_type == "gradiente":
                bg_type = "gradient"
            elif bg_type == "imagen":
                bg_type = "image"

        print(f"🔄 Cambiando tipo de fondo a: {bg_type}")

        # Habilitar/deshabilitar controles según el tipo
        is_color = bg_type == "color"
        is_gradient = bg_type == "gradient"
        is_image = bg_type == "image"

        # Color primario: habilitado para color sólido y gradiente
        primary_enabled = is_color or is_gradient
        self.color_primary_picker.color_picker.setEnabled(primary_enabled)
        self.color_primary_picker.color_input.setEnabled(primary_enabled)

        # Color secundario: solo habilitado para gradiente
        self.color_secondary_picker.color_picker.setEnabled(is_gradient)
        self.color_secondary_picker.color_input.setEnabled(is_gradient)

        # URL de imagen: solo habilitado para imagen
        self.image_url_input.setEnabled(is_image)

        self.on_slide_content_changed()


    def on_overlay_changed(self, enabled):
        """Handler cuando cambia el overlay"""
        self.overlay_opacity_spin.setEnabled(enabled)
        self.on_slide_content_changed()

    def add_slide(self):
        """Agregar nueva lámina"""
        new_slide = SlideItem(f"Lámina {len(self.slides) + 1}")
        self.slides.append(new_slide)
        self.update_slides_list()
        self.slides_list.setCurrentRow(len(self.slides) - 1)
        self.on_config_changed()

    def delete_slide(self):
        """Eliminar lámina seleccionada"""
        if len(self.slides) <= 1:
            QMessageBox.warning(self, "Advertencia", "Debe haber al menos una lámina.")
            return

        current_row = self.slides_list.currentRow()
        if current_row >= 0:
            reply = QMessageBox.question(
                self,
                "Confirmar eliminación",
                f"¿Eliminar la lámina '{self.slides[current_row].name}'?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.slides.pop(current_row)
                self.update_slides_list()
                if current_row >= len(self.slides):
                    current_row = len(self.slides) - 1
                self.slides_list.setCurrentRow(current_row)
                self.on_config_changed()

    def duplicate_slide(self):
        """Duplicar lámina seleccionada"""
        current_row = self.slides_list.currentRow()
        if current_row >= 0:
            original_slide = self.slides[current_row]

            # Crear nombre único
            base_name = original_slide.name
            counter = 1
            new_name = f"{base_name} - Copia"
            while any(slide.name == new_name for slide in self.slides):
                counter += 1
                new_name = f"{base_name} - Copia {counter}"

            # Duplicar lámina
            new_slide = SlideItem(new_name)
            new_slide.data = {
                "content": original_slide.data["content"].copy(),
                "background": original_slide.data["background"].copy(),
                "buttons": [btn.copy() for btn in original_slide.data["buttons"]]
            }

            self.slides.insert(current_row + 1, new_slide)
            self.update_slides_list()
            self.slides_list.setCurrentRow(current_row + 1)
            self.on_config_changed()

    def move_slide_up(self):
        """Mover lámina hacia arriba"""
        current_row = self.slides_list.currentRow()
        if current_row > 0:
            self.slides[current_row], self.slides[current_row - 1] = \
                self.slides[current_row - 1], self.slides[current_row]
            self.update_slides_list()
            self.slides_list.setCurrentRow(current_row - 1)
            self.on_config_changed()

    def move_slide_down(self):
        """Mover lámina hacia abajo"""
        current_row = self.slides_list.currentRow()
        if current_row >= 0 and current_row < len(self.slides) - 1:
            self.slides[current_row], self.slides[current_row + 1] = \
                self.slides[current_row + 1], self.slides[current_row]
            self.update_slides_list()
            self.slides_list.setCurrentRow(current_row + 1)
            self.on_config_changed()

    def update_slides_list(self):
        """Actualizar la lista de láminas"""
        # Guardar selección actual
        current_row = self.slides_list.currentRow()

        # Desconectar signal temporalmente
        self.slides_list.currentRowChanged.disconnect()

        # Limpiar y repoblar
        self.slides_list.clear()
        for slide in self.slides:
            display_name = slide.data["content"]["title"] or f"Lámina {len(self.slides)}"
            item = QListWidgetItem(display_name)
            self.slides_list.addItem(item)

        # Restaurar selección si es válida
        if 0 <= current_row < len(self.slides):
            self.slides_list.setCurrentRow(current_row)

        # Reconectar signal
        self.slides_list.currentRowChanged.connect(self.on_slide_selection_changed)

        # Actualizar botones
        current_row = self.slides_list.currentRow()
        self.delete_slide_btn.setEnabled(len(self.slides) > 1)
        self.duplicate_slide_btn.setEnabled(current_row >= 0)
        self.move_up_btn.setEnabled(current_row > 0)
        self.move_down_btn.setEnabled(current_row >= 0 and current_row < len(self.slides) - 1)

    def on_slide_selection_changed(self, current_row):
        """Handler cuando cambia la selección de lámina"""
        if current_row >= 0 and current_row < len(self.slides):
            # Evitar bucle infinito si ya estamos en esa lámina
            if self.current_slide_index == current_row:
                return

            self.current_slide_index = current_row
            self.update_slide_editor()
            #self.update_slides_list()

    def update_slide_editor(self):
        """Actualizar el editor con los datos de la lámina actual"""
        if not self.slides or self.current_slide_index >= len(self.slides):
            return

        current_slide = self.slides[self.current_slide_index]
        data = current_slide.data

        # Desconectar signals temporalmente para evitar loops
        self.disconnect_slide_signals()

        # Contenido
        self.eyebrows_input.setText(data["content"]["eyebrows"])
        self.title_input.setText(data["content"]["title"])
        self.text_input.setPlainText(data["content"]["text"])

        # Fondo
        self.background_type_combo.setCurrentText(data["background"]["type"])
        self.color_primary_picker.set_color(data["background"]["color_primary"])
        self.color_secondary_picker.set_color(data["background"]["color_secondary"])
        self.image_url_input.setText(data["background"]["image_url"])
        self.overlay_checkbox.setChecked(data["background"]["overlay_enabled"])
        self.overlay_opacity_spin.setValue(data["background"]["overlay_opacity"])

        # Actualizar estado de controles de fondo
        self.on_background_type_changed(data["background"]["type"])
        self.overlay_opacity_spin.setEnabled(data["background"]["overlay_enabled"])

        # Botones
        for i, button_data in enumerate(data["buttons"]):
            if i < len(self.button_groups):
                self.button_groups[i]["text"].setText(button_data["text"])
                self.button_groups[i]["link"].setText(button_data["link"])
                self.button_groups[i]["style"].setCurrentText(button_data["style"])

        # Reconectar signals
        self.connect_slide_signals()

    def disconnect_slide_signals(self):
        """Desconectar signals de la lámina temporalmente"""
        try:
            self.eyebrows_input.textChanged.disconnect(self.on_slide_content_changed)
            self.title_input.textChanged.disconnect(self.on_slide_content_changed)
            self.text_input.textChanged.disconnect(self.on_slide_content_changed)
            self.background_type_combo.currentTextChanged.disconnect(self.on_background_type_changed)
            self.color_primary_picker.color_changed.disconnect(self.on_slide_content_changed)
            self.color_secondary_picker.color_changed.disconnect(self.on_slide_content_changed)
            self.image_url_input.textChanged.disconnect(self.on_slide_content_changed)
            self.overlay_checkbox.toggled.disconnect(self.on_overlay_changed)
            self.overlay_opacity_spin.valueChanged.disconnect(self.on_slide_content_changed)

            for button_controls in self.button_groups:
                button_controls["text"].textChanged.disconnect(self.on_slide_content_changed)
                button_controls["link"].textChanged.disconnect(self.on_slide_content_changed)
                button_controls["style"].currentTextChanged.disconnect(self.on_slide_content_changed)
        except TypeError:
            # Ignorar si ya están desconectados
            pass

    def connect_slide_signals(self):
        """Reconectar signals de la lámina"""
        self.eyebrows_input.textChanged.connect(self.on_slide_content_changed)
        self.title_input.textChanged.connect(self.on_slide_content_changed)
        self.text_input.textChanged.connect(self.on_slide_content_changed)
        self.background_type_combo.currentTextChanged.connect(self.on_background_type_changed)
        self.color_primary_picker.color_changed.connect(self.on_slide_content_changed)
        self.color_secondary_picker.color_changed.connect(self.on_slide_content_changed)
        self.image_url_input.textChanged.connect(self.on_slide_content_changed)
        self.overlay_checkbox.toggled.connect(self.on_overlay_changed)
        self.overlay_opacity_spin.valueChanged.connect(self.on_slide_content_changed)

        for button_controls in self.button_groups:
            button_controls["text"].textChanged.connect(self.on_slide_content_changed)
            button_controls["link"].textChanged.connect(self.on_slide_content_changed)
            button_controls["style"].currentTextChanged.connect(self.on_slide_content_changed)
