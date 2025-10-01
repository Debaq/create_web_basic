from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QCheckBox, QComboBox, QLabel, QTabWidget,
    QListWidget, QListWidgetItem, QPushButton, QGridLayout,
    QMessageBox, QInputDialog
)
from PySide6.QtCore import Signal, Qt
from ui_tools import ColorPickerWithInput, FontComboBox, RainbowColorWidget
from icon_inputs import IconLineEdit, IconTextEdit


class CardItem:
    """Representa una card individual"""

    def __init__(self, card_type, name="Card 1"):
        self.card_type = card_type  # "basic", "news", "pill", "simple"
        self.name = name
        self.data = {
            "content": {
                "icon": "",
                "title": "Título de la card",
                "description": "Descripción de la card",
                "pill_text": "",      # solo para pill
                "meta": "",           # solo para news
                "image_url": ""       # solo para news
            },
            "style": {
                "pill_color": "#007bff",  # solo para pill
                "elevation": "shadow",
                "border": "rounded"
            },
            "actions": {
                "button": {
                    "text": "",
                    "link": "",
                    "style": "primary"
                },
                "read_more_link": ""  # solo para news
            }
        }


class CardsConfigPanel(QWidget):
    """Panel de configuración de cards"""

    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)
    # Signal específico para cambios de color
    color_changed = Signal(str, str, str)  # section_type, color_key, color_value

    def __init__(self, active_cdns=None, parent=None):
        super().__init__(parent)

        # CDNs activos para fuentes e iconos
        self.active_cdns = active_cdns or {}

        # Mapeo de colores locales de cards a colores globales
        self.color_mapping = {
            "eyebrow_color": "section_eyebrow"
        }

        # Tipos de cards disponibles
        self.card_types = {
            "basic": "Card Básica",
            "news": "News Card",
            "pill": "Card con Pill",
            "simple": "Card Simple"
        }

        # Datos de configuración de cards
        self.config_data = {
            "enabled": True,
            "basic": {
                "section_header": {
                    "eyebrow": "",
                    "title": "Nuestros Servicios",
                    "description": "Conoce todo lo que podemos hacer por ti"
                },
                "eyebrow_rainbow": False,
                "eyebrow_color": "#6c757d",
                "grid_columns": 3,
                "title_font": "system-ui, sans-serif",
                "text_font": "system-ui, sans-serif"
            },
            "cards": []
        }

        # Lista de cards
        self.cards = [CardItem("basic", "Card 1")]  # Comenzar con una card por defecto

        # Referencias a widgets
        self.cards_list = None
        self.card_editor_tabs = None
        self.current_card_index = 0

        # Referencias a controles del editor de card
        self.card_controls = {}

        # Referencias a color pickers
        self.color_pickers = {}

        self.setup_ui()
        self.connect_signals()
        self.update_cards_list()
        self.update_card_editor()

    def setup_ui(self):
        """Configurar la interfaz"""
        layout = QVBoxLayout(self)

        # Checkbox principal para activar/desactivar
        self.enabled_checkbox = QCheckBox("Activar Cards")
        self.enabled_checkbox.setChecked(self.config_data["enabled"])
        layout.addWidget(self.enabled_checkbox)

        # Tabs de configuración
        self.tabs = QTabWidget()
        self.tabs.setEnabled(self.config_data["enabled"])
        layout.addWidget(self.tabs)

        # Crear tabs
        self.tabs.addTab(self.create_basic_tab(), "Básico")
        self.tabs.addTab(self.create_cards_tab(), "Cards")

    def create_basic_tab(self):
        """Tab de configuración básica"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Section header
        header_group = QGroupBox("Section Header")
        header_layout = QFormLayout(header_group)

        # Eyebrow
        self.eyebrow_input = IconLineEdit(self.config_data["basic"]["section_header"]["eyebrow"], self.active_cdns)
        self.eyebrow_input.setPlaceholderText("Eyebrow opcional")
        header_layout.addRow("Eyebrow:", self.eyebrow_input)

        # Título
        self.section_title_input = IconLineEdit(self.config_data["basic"]["section_header"]["title"], self.active_cdns)
        self.section_title_input.setPlaceholderText("Título de la sección")
        header_layout.addRow("Título:", self.section_title_input)

        # Descripción
        self.section_description_input = IconTextEdit(self.config_data["basic"]["section_header"]["description"], self.active_cdns)
        self.section_description_input.setPlaceholderText("Descripción de la sección")
        self.section_description_input.setMaximumHeight(80)
        header_layout.addRow("Descripción:", self.section_description_input)

        layout.addWidget(header_group)

        # Configuración de eyebrows
        eyebrow_group = QGroupBox("Eyebrow Styling")
        eyebrow_layout = QFormLayout(eyebrow_group)

        self.eyebrow_color_widget = RainbowColorWidget(self.config_data["basic"]["eyebrow_color"])
        self.eyebrow_color_widget.set_rainbow_enabled(self.config_data["basic"]["eyebrow_rainbow"])
        # Conectar al handler de color específico
        self.eyebrow_color_widget.color_changed.connect(lambda color: self.on_cards_color_changed("eyebrow_color", color))
        self.color_pickers["eyebrow_color"] = self.eyebrow_color_widget
        eyebrow_layout.addRow("Color:", self.eyebrow_color_widget)

        layout.addWidget(eyebrow_group)

        # Grid layout
        grid_group = QGroupBox("Layout")
        grid_layout = QFormLayout(grid_group)

        self.grid_columns_combo = QComboBox()
        self.grid_columns_combo.addItem("1 Columna", 1)
        self.grid_columns_combo.addItem("2 Columnas", 2)
        self.grid_columns_combo.addItem("3 Columnas", 3)
        self.grid_columns_combo.addItem("4 Columnas", 4)

        # Seleccionar valor actual
        for i in range(self.grid_columns_combo.count()):
            if self.grid_columns_combo.itemData(i) == self.config_data["basic"]["grid_columns"]:
                self.grid_columns_combo.setCurrentIndex(i)
                break

        grid_layout.addRow("Columnas:", self.grid_columns_combo)

        layout.addWidget(grid_group)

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
        layout.addStretch()

        return tab

    def create_cards_tab(self):
        """Tab de gestión de cards"""
        tab = QWidget()
        layout = QHBoxLayout(tab)

        # Panel izquierdo: Gestión de cards
        left_panel = QGroupBox("Gestión de Cards")
        left_layout = QVBoxLayout(left_panel)

        # Lista de cards
        self.cards_list = QListWidget()
        self.cards_list.setMaximumWidth(200)
        left_layout.addWidget(self.cards_list)

        # Botones de control
        buttons_layout = QGridLayout()

        self.add_card_btn = QPushButton("Agregar")
        self.delete_card_btn = QPushButton("Eliminar")
        self.duplicate_card_btn = QPushButton("Duplicar")
        self.move_up_btn = QPushButton("↑ Subir")
        self.move_down_btn = QPushButton("↓ Bajar")

        buttons_layout.addWidget(self.add_card_btn, 0, 0)
        buttons_layout.addWidget(self.delete_card_btn, 0, 1)
        buttons_layout.addWidget(self.duplicate_card_btn, 1, 0)
        buttons_layout.addWidget(self.move_up_btn, 1, 1)
        buttons_layout.addWidget(self.move_down_btn, 2, 0)

        left_layout.addLayout(buttons_layout)
        layout.addWidget(left_panel)

        # Panel derecho: Editor de card
        right_panel = QGroupBox("Editor de Card")
        right_layout = QVBoxLayout(right_panel)

        # Tabs del editor de card
        self.card_editor_tabs = QTabWidget()
        right_layout.addWidget(self.card_editor_tabs)

        # Crear tabs del editor
        self.card_editor_tabs.addTab(self.create_content_tab(), "Contenido")
        self.card_editor_tabs.addTab(self.create_style_tab(), "Estilo")
        self.card_editor_tabs.addTab(self.create_actions_tab(), "Acciones")

        layout.addWidget(right_panel)

        return tab

    def create_content_tab(self):
        """Tab de contenido de la card"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Icono
        self.icon_input = IconLineEdit("", self.active_cdns)
        self.icon_input.setPlaceholderText("🎯 o icono")
        layout.addRow("Icono:", self.icon_input)

        # Título
        self.title_input = IconLineEdit("", self.active_cdns)
        self.title_input.setPlaceholderText("Título de la card")
        layout.addRow("Título:", self.title_input)

        # Descripción
        self.description_input = IconTextEdit("", self.active_cdns)
        self.description_input.setPlaceholderText("Descripción de la card")
        self.description_input.setMaximumHeight(100)
        layout.addRow("Descripción:", self.description_input)

        # Pill/Badge (solo para card con pill)
        self.pill_input = IconLineEdit("", self.active_cdns)
        self.pill_input.setPlaceholderText("Texto del pill/badge")
        layout.addRow("Pill/Badge:", self.pill_input)

        # Meta información (solo para news card)
        self.meta_input = IconLineEdit("", self.active_cdns)
        self.meta_input.setPlaceholderText("📅 Fecha, 📍 Lugar, etc.")
        layout.addRow("Meta info:", self.meta_input)

        # Imagen URL (solo para news card)
        self.image_url_input = IconLineEdit("", self.active_cdns)
        self.image_url_input.setPlaceholderText("https://ejemplo.com/imagen.jpg")
        layout.addRow("Imagen URL:", self.image_url_input)

        return tab

    def create_style_tab(self):
        """Tab de configuración de estilo"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Color del pill (solo para card con pill)
        self.pill_color_picker = ColorPickerWithInput("#007bff")
        layout.addRow("Color del pill:", self.pill_color_picker)

        # Elevación
        self.elevation_combo = QComboBox()
        self.elevation_combo.addItem("Sin sombra", "none")
        self.elevation_combo.addItem("Sombra ligera", "shadow")
        self.elevation_combo.addItem("Sombra media", "shadow-lg")
        self.elevation_combo.addItem("Sombra intensa", "shadow-xl")
        layout.addRow("Elevación:", self.elevation_combo)

        # Bordes
        self.border_combo = QComboBox()
        self.border_combo.addItem("Redondeados", "rounded")
        self.border_combo.addItem("Muy redondeados", "rounded-lg")
        self.border_combo.addItem("Sin redondear", "rounded-0")
        layout.addRow("Bordes:", self.border_combo)

        return tab

    def create_actions_tab(self):
        """Tab de configuración de acciones"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Botón principal (para card básica)
        button_group = QGroupBox("Botón Principal")
        button_layout = QFormLayout(button_group)

        self.button_text_input = IconLineEdit("", self.active_cdns)
        self.button_text_input.setPlaceholderText("Texto del botón")
        button_layout.addRow("Texto:", self.button_text_input)

        self.button_link_input = IconLineEdit("", self.active_cdns)
        self.button_link_input.setPlaceholderText("https://ejemplo.com")
        button_layout.addRow("Enlace:", self.button_link_input)

        self.button_style_combo = QComboBox()
        self.button_style_combo.addItems([
            "primary", "secondary", "success", "danger", "warning", "info",
            "outline-primary", "outline-secondary", "outline-success",
            "outline-danger", "outline-warning", "outline-info"
        ])
        button_layout.addRow("Estilo:", self.button_style_combo)

        layout.addWidget(button_group)

        # Enlace "Leer más" (para news card)
        readmore_group = QGroupBox("Enlace 'Leer Más'")
        readmore_layout = QFormLayout(readmore_group)

        self.readmore_link_input = IconLineEdit("", self.active_cdns)
        self.readmore_link_input.setPlaceholderText("https://ejemplo.com/noticia")
        readmore_layout.addRow("Enlace:", self.readmore_link_input)

        layout.addWidget(readmore_group)
        layout.addStretch()

        return tab

    def connect_signals(self):
        """Conectar signals de cambios"""
        # Checkbox principal
        self.enabled_checkbox.toggled.connect(self.on_enabled_changed)

        # Tab básico - Section header
        self.eyebrow_input.textChanged.connect(self.on_config_changed)
        self.section_title_input.textChanged.connect(self.on_config_changed)
        self.section_description_input.textChanged.connect(self.on_config_changed)

        # Eyebrow styling - rainbow_changed ya conectado en create_basic_tab
        self.eyebrow_color_widget.rainbow_changed.connect(self.on_config_changed)
        # color_changed ya conectado en create_basic_tab

        # Layout y fuentes
        self.grid_columns_combo.currentTextChanged.connect(self.on_config_changed)
        self.title_font_combo.currentTextChanged.connect(self.on_config_changed)
        self.text_font_combo.currentTextChanged.connect(self.on_config_changed)

        # Gestión de cards
        self.add_card_btn.clicked.connect(self.add_card)
        self.delete_card_btn.clicked.connect(self.delete_card)
        self.duplicate_card_btn.clicked.connect(self.duplicate_card)
        self.move_up_btn.clicked.connect(self.move_card_up)
        self.move_down_btn.clicked.connect(self.move_card_down)
        self.cards_list.currentRowChanged.connect(self.on_card_selection_changed)

        # Editor de card - Contenido
        self.icon_input.textChanged.connect(self.on_card_content_changed)
        self.title_input.textChanged.connect(self.on_card_content_changed)
        self.description_input.textChanged.connect(self.on_card_content_changed)
        self.pill_input.textChanged.connect(self.on_card_content_changed)
        self.meta_input.textChanged.connect(self.on_card_content_changed)
        self.image_url_input.textChanged.connect(self.on_card_content_changed)

        # Editor de card - Estilo
        self.pill_color_picker.color_changed.connect(self.on_card_content_changed)
        self.elevation_combo.currentTextChanged.connect(self.on_card_content_changed)
        self.border_combo.currentTextChanged.connect(self.on_card_content_changed)

        # Editor de card - Acciones
        self.button_text_input.textChanged.connect(self.on_card_content_changed)
        self.button_link_input.textChanged.connect(self.on_card_content_changed)
        self.button_style_combo.currentTextChanged.connect(self.on_card_content_changed)
        self.readmore_link_input.textChanged.connect(self.on_card_content_changed)

    def on_cards_color_changed(self, local_color_key, new_color):
        """Handler cuando cambia un color específico de cards"""
        # Actualizar config local
        self.config_data["basic"][local_color_key] = new_color

        # Obtener la clave global correspondiente
        if local_color_key in self.color_mapping:
            global_color_key = self.color_mapping[local_color_key]
            # Emitir signal para sincronizar con general_config
            self.color_changed.emit("cards", global_color_key, new_color)

        # Emitir cambio de configuración
        self.on_config_changed()

    def initialize_colors_from_general(self, general_colors):
        """Inicializar colores de cards desde general_config al inicio"""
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
            picker.color_changed.connect(lambda color, key=local_color_key: self.on_cards_color_changed(key, color))

            # Solo emitir config_changed, no color_changed para evitar bucle
            self.config_changed.emit(self.config_data)

    def on_enabled_changed(self, enabled):
        """Handler cuando se activa/desactiva las cards"""
        self.config_data["enabled"] = enabled
        self.tabs.setEnabled(enabled)
        self.on_config_changed()

    def on_config_changed(self):
        """Handler cuando cambia alguna configuración"""
        self.update_config_data()
        self.config_changed.emit(self.config_data)

    def on_card_content_changed(self):
        """Handler cuando cambia el contenido de la card actual"""
        if not self.cards or self.current_card_index >= len(self.cards):
            return

        current_card = self.cards[self.current_card_index]

        # Actualizar datos de contenido
        current_card.data["content"]["icon"] = self.icon_input.text()
        current_card.data["content"]["title"] = self.title_input.text()
        current_card.data["content"]["description"] = self.description_input.toPlainText()
        current_card.data["content"]["pill_text"] = self.pill_input.text()
        current_card.data["content"]["meta"] = self.meta_input.text()
        current_card.data["content"]["image_url"] = self.image_url_input.text()

        # Actualizar datos de estilo
        current_card.data["style"]["pill_color"] = self.pill_color_picker.get_color()
        current_card.data["style"]["elevation"] = self.elevation_combo.currentData() or self.elevation_combo.currentText()
        current_card.data["style"]["border"] = self.border_combo.currentData() or self.border_combo.currentText()

        # Actualizar datos de acciones
        current_card.data["actions"]["button"]["text"] = self.button_text_input.text()
        current_card.data["actions"]["button"]["link"] = self.button_link_input.text()
        current_card.data["actions"]["button"]["style"] = self.button_style_combo.currentText()
        current_card.data["actions"]["read_more_link"] = self.readmore_link_input.text()

        self.on_config_changed()

        # Actualizar lista si cambió el título
        self.update_cards_list()

    def add_card(self):
        """Agregar nueva card con selector de tipo"""
        # Mostrar selector de tipo de card
        items = list(self.card_types.values())
        item, ok = QInputDialog.getItem(
            self,
            "Tipo de Card",
            "Selecciona el tipo de card:",
            items,
            0,
            False
        )

        if not ok:
            return

        # Encontrar el tipo correspondiente
        card_type = None
        for key, value in self.card_types.items():
            if value == item:
                card_type = key
                break

        if not card_type:
            return

        # Crear nueva card
        new_card = CardItem(card_type, f"Card {len(self.cards) + 1}")
        self.cards.append(new_card)
        self.update_cards_list()
        self.cards_list.setCurrentRow(len(self.cards) - 1)
        self.on_config_changed()

    def delete_card(self):
        """Eliminar card seleccionada"""
        if len(self.cards) <= 1:
            QMessageBox.warning(self, "Advertencia", "Debe haber al menos una card.")
            return

        current_row = self.cards_list.currentRow()
        if current_row >= 0:
            reply = QMessageBox.question(
                self,
                "Confirmar eliminación",
                f"¿Eliminar la card '{self.cards[current_row].name}'?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.cards.pop(current_row)
                self.update_cards_list()
                if current_row >= len(self.cards):
                    current_row = len(self.cards) - 1
                self.cards_list.setCurrentRow(current_row)
                self.on_config_changed()

    def duplicate_card(self):
        """Duplicar card seleccionada"""
        current_row = self.cards_list.currentRow()
        if current_row >= 0:
            original_card = self.cards[current_row]

            # Crear nombre único
            base_name = original_card.name
            counter = 1
            new_name = f"{base_name} - Copia"
            while any(card.name == new_name for card in self.cards):
                counter += 1
                new_name = f"{base_name} - Copia {counter}"

            # Duplicar card
            new_card = CardItem(original_card.card_type, new_name)
            new_card.data = {
                "content": original_card.data["content"].copy(),
                "style": original_card.data["style"].copy(),
                "actions": {
                    "button": original_card.data["actions"]["button"].copy(),
                    "read_more_link": original_card.data["actions"]["read_more_link"]
                }
            }

            self.cards.insert(current_row + 1, new_card)
            self.update_cards_list()
            self.cards_list.setCurrentRow(current_row + 1)
            self.on_config_changed()

    def move_card_up(self):
        """Mover card hacia arriba"""
        current_row = self.cards_list.currentRow()
        if current_row > 0:
            self.cards[current_row], self.cards[current_row - 1] = \
                self.cards[current_row - 1], self.cards[current_row]
            self.update_cards_list()
            self.cards_list.setCurrentRow(current_row - 1)
            self.on_config_changed()

    def move_card_down(self):
        """Mover card hacia abajo"""
        current_row = self.cards_list.currentRow()
        if current_row >= 0 and current_row < len(self.cards) - 1:
            self.cards[current_row], self.cards[current_row + 1] = \
                self.cards[current_row + 1], self.cards[current_row]
            self.update_cards_list()
            self.cards_list.setCurrentRow(current_row + 1)
            self.on_config_changed()

    def update_cards_list(self):
        """Actualizar la lista de cards"""
        # Guardar selección actual
        current_row = self.cards_list.currentRow()

        # Desconectar signal temporalmente
        self.cards_list.currentRowChanged.disconnect()

        # Limpiar y repoblar
        self.cards_list.clear()
        for card in self.cards:
            display_name = card.data["content"]["title"] or f"{self.card_types[card.card_type]} - {card.name}"
            display_name += f" ({self.card_types[card.card_type]})"
            item = QListWidgetItem(display_name)
            self.cards_list.addItem(item)

        # Restaurar selección si es válida
        if 0 <= current_row < len(self.cards):
            self.cards_list.setCurrentRow(current_row)

        # Reconectar signal
        self.cards_list.currentRowChanged.connect(self.on_card_selection_changed)

        # Actualizar botones
        current_row = self.cards_list.currentRow()
        self.delete_card_btn.setEnabled(len(self.cards) > 1)
        self.duplicate_card_btn.setEnabled(current_row >= 0)
        self.move_up_btn.setEnabled(current_row > 0)
        self.move_down_btn.setEnabled(current_row >= 0 and current_row < len(self.cards) - 1)

    def on_card_selection_changed(self, current_row):
        """Handler cuando cambia la selección de card"""
        if current_row >= 0 and current_row < len(self.cards):
            # Evitar bucle infinito si ya estamos en esa card
            if self.current_card_index == current_row:
                return

            self.current_card_index = current_row
            self.update_card_editor()

    def update_card_editor(self):
        """Actualizar el editor con los datos de la card actual"""
        if not self.cards or self.current_card_index >= len(self.cards):
            return

        current_card = self.cards[self.current_card_index]
        data = current_card.data
        card_type = current_card.card_type

        # Desconectar signals temporalmente para evitar loops
        self.disconnect_card_signals()

        # Contenido
        self.icon_input.setText(data["content"]["icon"])
        self.title_input.setText(data["content"]["title"])
        self.description_input.setPlainText(data["content"]["description"])
        self.pill_input.setText(data["content"]["pill_text"])
        self.meta_input.setText(data["content"]["meta"])
        self.image_url_input.setText(data["content"]["image_url"])

        # Estilo
        self.pill_color_picker.set_color(data["style"]["pill_color"])
        self.elevation_combo.setCurrentText(data["style"]["elevation"])
        self.border_combo.setCurrentText(data["style"]["border"])

        # Acciones
        self.button_text_input.setText(data["actions"]["button"]["text"])
        self.button_link_input.setText(data["actions"]["button"]["link"])
        self.button_style_combo.setCurrentText(data["actions"]["button"]["style"])
        self.readmore_link_input.setText(data["actions"]["read_more_link"])

        # Mostrar/ocultar campos según el tipo de card
        self.update_fields_visibility(card_type)

        # Reconectar signals
        self.connect_card_signals()

    def update_fields_visibility(self, card_type):
        """Actualizar visibilidad de campos según el tipo de card"""
        # Por defecto ocultar todos los campos específicos
        self.pill_input.setVisible(card_type == "pill")
        self.meta_input.setVisible(card_type == "news")
        self.image_url_input.setVisible(card_type == "news")

        # Estilo - pill color solo para cards con pill
        self.pill_color_picker.setEnabled(card_type == "pill")

        # Acciones según el tipo
        button_visible = card_type == "basic"
        readmore_visible = card_type == "news"

        self.button_text_input.setVisible(button_visible)
        self.button_link_input.setVisible(button_visible)
        self.button_style_combo.setVisible(readmore_visible)
        self.readmore_link_input.setVisible(readmore_visible)

        # Actualizar labels en el form layout si es necesario
        # (esto requeriría más lógica para acceder al FormLayout)

    def disconnect_card_signals(self):
        """Desconectar signals de la card temporalmente"""
        try:
            self.icon_input.textChanged.disconnect(self.on_card_content_changed)
            self.title_input.textChanged.disconnect(self.on_card_content_changed)
            self.description_input.textChanged.disconnect(self.on_card_content_changed)
            self.pill_input.textChanged.disconnect(self.on_card_content_changed)
            self.meta_input.textChanged.disconnect(self.on_card_content_changed)
            self.image_url_input.textChanged.disconnect(self.on_card_content_changed)
            self.pill_color_picker.color_changed.disconnect(self.on_card_content_changed)
            self.elevation_combo.currentTextChanged.disconnect(self.on_card_content_changed)
            self.border_combo.currentTextChanged.disconnect(self.on_card_content_changed)
            self.button_text_input.textChanged.disconnect(self.on_card_content_changed)
            self.button_link_input.textChanged.disconnect(self.on_card_content_changed)
            self.button_style_combo.currentTextChanged.disconnect(self.on_card_content_changed)
            self.readmore_link_input.textChanged.disconnect(self.on_card_content_changed)
        except TypeError:
            # Ignorar si ya están desconectados
            pass

    def connect_card_signals(self):
        """Reconectar signals de la card"""
        self.icon_input.textChanged.connect(self.on_card_content_changed)
        self.title_input.textChanged.connect(self.on_card_content_changed)
        self.description_input.textChanged.connect(self.on_card_content_changed)
        self.pill_input.textChanged.connect(self.on_card_content_changed)
        self.meta_input.textChanged.connect(self.on_card_content_changed)
        self.image_url_input.textChanged.connect(self.on_card_content_changed)
        self.pill_color_picker.color_changed.connect(self.on_card_content_changed)
        self.elevation_combo.currentTextChanged.connect(self.on_card_content_changed)
        self.border_combo.currentTextChanged.connect(self.on_card_content_changed)
        self.button_text_input.textChanged.connect(self.on_card_content_changed)
        self.button_link_input.textChanged.connect(self.on_card_content_changed)
        self.button_style_combo.currentTextChanged.connect(self.on_card_content_changed)
        self.readmore_link_input.textChanged.connect(self.on_card_content_changed)

    def update_config_data(self):
        """Actualizar los datos de configuración desde la UI"""
        # Básico - Section header
        self.config_data["basic"]["section_header"]["eyebrow"] = self.eyebrow_input.text()
        self.config_data["basic"]["section_header"]["title"] = self.section_title_input.text()
        self.config_data["basic"]["section_header"]["description"] = self.section_description_input.toPlainText()

        # Eyebrow styling
        self.config_data["basic"]["eyebrow_rainbow"] = self.eyebrow_color_widget.is_rainbow_enabled()
        self.config_data["basic"]["eyebrow_color"] = self.eyebrow_color_widget.get_color()

        # Layout y fuentes
        self.config_data["basic"]["grid_columns"] = self.grid_columns_combo.currentData() or 3
        self.config_data["basic"]["title_font"] = self.title_font_combo.get_font_family()
        self.config_data["basic"]["text_font"] = self.text_font_combo.get_font_family()

        # Cards
        self.config_data["cards"] = []
        for card in self.cards:
            self.config_data["cards"].append({
                "name": card.name,
                "type": card.card_type,
                "data": card.data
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

        # Actualizar combos de fuentes
        if hasattr(self, 'title_font_combo') and hasattr(self, 'text_font_combo'):
            active_fonts = [key for key, data in active_cdns.items()
                           if data.get("enabled") and "fonts" in key]
            self.title_font_combo.update_active_fonts(active_fonts)
            self.text_font_combo.update_active_fonts(active_fonts)

        # Actualizar IconLineEdit e IconTextEdit
        if hasattr(self, 'eyebrow_input'):
            self.eyebrow_input.update_active_cdns(active_cdns)
        if hasattr(self, 'section_title_input'):
            self.section_title_input.update_active_cdns(active_cdns)
        if hasattr(self, 'section_description_input'):
            self.section_description_input.update_active_cdns(active_cdns)
        if hasattr(self, 'icon_input'):
            self.icon_input.update_active_cdns(active_cdns)
        if hasattr(self, 'title_input'):
            self.title_input.update_active_cdns(active_cdns)
        if hasattr(self, 'description_input'):
            self.description_input.update_active_cdns(active_cdns)
        if hasattr(self, 'pill_input'):
            self.pill_input.update_active_cdns(active_cdns)
        if hasattr(self, 'meta_input'):
            self.meta_input.update_active_cdns(active_cdns)
        if hasattr(self, 'image_url_input'):
            self.image_url_input.update_active_cdns(active_cdns)
        if hasattr(self, 'button_text_input'):
            self.button_text_input.update_active_cdns(active_cdns)
        if hasattr(self, 'button_link_input'):
            self.button_link_input.update_active_cdns(active_cdns)
        if hasattr(self, 'readmore_link_input'):
            self.readmore_link_input.update_active_cdns(active_cdns)
