from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QCheckBox, QComboBox, QLabel, QTabWidget,
    QListWidget, QListWidgetItem, QPushButton, QTextEdit, QGridLayout, 
    QMessageBox, QInputDialog
)
from PySide6.QtCore import Signal, Qt
from ui_tools import ColorPickerWithInput, FontComboBox, RainbowColorWidget
from icon_inputs import IconLineEdit, IconTextEdit


class TimelineItem:
    """Representa un elemento individual del timeline"""
    
    def __init__(self, name="Item 1"):
        self.name = name
        self.data = {
            "content": {
                "title": "Título del elemento",
                "description": "Descripción del elemento del timeline",
                "date": "",
                "icon": "",
                "link": ""
            },
            "style": {
                "highlight": False,
                "custom_color": "#007bff"
            }
        }


class TimelineConfigPanel(QWidget):
    """Panel de configuración del timeline"""
    
    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)
    
    def __init__(self, active_cdns=None, parent=None):
        super().__init__(parent)
        
        # CDNs activos para fuentes e iconos
        self.active_cdns = active_cdns or {}
        
        # Datos de configuración del timeline
        self.config_data = {
            "enabled": True,
            "basic": {
                "section_header": {
                    "eyebrow": "Hoja de ruta",
                    "title": "Etapas del proyecto", 
                    "description": "El proyecto se desarrolla en varias etapas, cada una con objetivos específicos."
                },
                "eyebrow_rainbow": False,
                "eyebrow_color": "#6c757d",
                "title_font": "system-ui, sans-serif",
                "text_font": "system-ui, sans-serif",
                "timeline_style": {
                    "orientation": "vertical",
                    "line_color": "#dee2e6",
                    "line_width": 2,
                    "item_spacing": "normal",
                    "connector_style": "line"
                }
            },
            "items": []
        }
        
        # Lista de items del timeline
        self.timeline_items = [TimelineItem("Item 1")]  # Comenzar con un item por defecto
        
        # Referencias a widgets
        self.items_list = None
        self.item_editor_tabs = None
        self.current_item_index = 0
        
        self.setup_ui()
        self.connect_signals()
        self.update_items_list()
        self.update_item_editor()
    
    def setup_ui(self):
        """Configurar la interfaz"""
        layout = QVBoxLayout(self)
        
        # Checkbox principal para activar/desactivar
        self.enabled_checkbox = QCheckBox("Activar Timeline")
        self.enabled_checkbox.setChecked(self.config_data["enabled"])
        layout.addWidget(self.enabled_checkbox)
        
        # Tabs de configuración
        self.tabs = QTabWidget()
        self.tabs.setEnabled(self.config_data["enabled"])
        layout.addWidget(self.tabs)
        
        # Crear tabs
        self.tabs.addTab(self.create_basic_tab(), "Básico")
        self.tabs.addTab(self.create_items_tab(), "Items")
    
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
        
        # Configuración del timeline
        timeline_group = QGroupBox("Configuración del Timeline")
        timeline_layout = QFormLayout(timeline_group)
        
        # Orientación
        self.orientation_combo = QComboBox()
        self.orientation_combo.addItem("Vertical", "vertical")
        self.orientation_combo.addItem("Horizontal", "horizontal")
        self.orientation_combo.setCurrentText(self.config_data["basic"]["timeline_style"]["orientation"])
        timeline_layout.addRow("Orientación:", self.orientation_combo)
        
        # Color de línea
        self.line_color_picker = ColorPickerWithInput(self.config_data["basic"]["timeline_style"]["line_color"])
        timeline_layout.addRow("Color de línea:", self.line_color_picker)
        
        # Ancho de línea
        self.line_width_combo = QComboBox()
        self.line_width_combo.addItem("Fina (1px)", 1)
        self.line_width_combo.addItem("Normal (2px)", 2)
        self.line_width_combo.addItem("Gruesa (3px)", 3)
        self.line_width_combo.addItem("Extra gruesa (4px)", 4)
        
        # Seleccionar valor actual
        for i in range(self.line_width_combo.count()):
            if self.line_width_combo.itemData(i) == self.config_data["basic"]["timeline_style"]["line_width"]:
                self.line_width_combo.setCurrentIndex(i)
                break
        
        timeline_layout.addRow("Ancho de línea:", self.line_width_combo)
        
        # Espaciado entre items
        self.spacing_combo = QComboBox()
        self.spacing_combo.addItem("Compacto", "compact")
        self.spacing_combo.addItem("Normal", "normal")
        self.spacing_combo.addItem("Amplio", "wide")
        self.spacing_combo.setCurrentText(self.config_data["basic"]["timeline_style"]["item_spacing"])
        timeline_layout.addRow("Espaciado:", self.spacing_combo)
        
        # Estilo del conector
        self.connector_combo = QComboBox()
        self.connector_combo.addItem("Línea continua", "line")
        self.connector_combo.addItem("Puntos", "dots")
        self.connector_combo.addItem("Línea punteada", "dashed")
        self.connector_combo.setCurrentText(self.config_data["basic"]["timeline_style"]["connector_style"])
        timeline_layout.addRow("Estilo conector:", self.connector_combo)
        
        layout.addWidget(timeline_group)
        layout.addStretch()
        
        return tab
    
    def create_items_tab(self):
        """Tab de gestión de items del timeline"""
        tab = QWidget()
        layout = QHBoxLayout(tab)
        
        # Panel izquierdo: Gestión de items
        left_panel = QGroupBox("Gestión de Items")
        left_layout = QVBoxLayout(left_panel)
        
        # Lista de items
        self.items_list = QListWidget()
        self.items_list.setMaximumWidth(200)
        left_layout.addWidget(self.items_list)
        
        # Botones de control
        buttons_layout = QGridLayout()
        
        self.add_item_btn = QPushButton("Agregar")
        self.delete_item_btn = QPushButton("Eliminar")
        self.duplicate_item_btn = QPushButton("Duplicar")
        self.move_up_btn = QPushButton("↑ Subir")
        self.move_down_btn = QPushButton("↓ Bajar")
        
        buttons_layout.addWidget(self.add_item_btn, 0, 0)
        buttons_layout.addWidget(self.delete_item_btn, 0, 1)
        buttons_layout.addWidget(self.duplicate_item_btn, 1, 0)
        buttons_layout.addWidget(self.move_up_btn, 1, 1)
        buttons_layout.addWidget(self.move_down_btn, 2, 0)
        
        left_layout.addLayout(buttons_layout)
        layout.addWidget(left_panel)
        
        # Panel derecho: Editor de item
        right_panel = QGroupBox("Editor de Item")
        right_layout = QVBoxLayout(right_panel)
        
        # Tabs del editor de item
        self.item_editor_tabs = QTabWidget()
        right_layout.addWidget(self.item_editor_tabs)
        
        # Crear tabs del editor
        self.item_editor_tabs.addTab(self.create_content_tab(), "Contenido")
        self.item_editor_tabs.addTab(self.create_style_tab(), "Estilo")
        
        layout.addWidget(right_panel)
        
        return tab
    
    def create_content_tab(self):
        """Tab de contenido del item"""
        tab = QWidget()
        layout = QFormLayout(tab)
        
        # Título
        self.title_input = IconLineEdit("", self.active_cdns)
        self.title_input.setPlaceholderText("Título del elemento")
        layout.addRow("Título:", self.title_input)
        
        # Descripción
        self.description_input = IconTextEdit("", self.active_cdns)
        self.description_input.setPlaceholderText("Descripción del elemento")
        self.description_input.setMaximumHeight(100)
        layout.addRow("Descripción:", self.description_input)
        
        # Fecha (opcional)
        self.date_input = IconLineEdit("", self.active_cdns)
        self.date_input.setPlaceholderText("Julio 2025, 2026-2035, etc.")
        layout.addRow("Fecha:", self.date_input)
        
        # Icono (opcional)
        self.icon_input = IconLineEdit("", self.active_cdns)
        self.icon_input.setPlaceholderText("🎯 o icono")
        layout.addRow("Icono:", self.icon_input)
        
        # Enlace (opcional)
        self.link_input = IconLineEdit("", self.active_cdns)
        self.link_input.setPlaceholderText("https://ejemplo.com")
        layout.addRow("Enlace:", self.link_input)
        
        return tab
    
    def create_style_tab(self):
        """Tab de configuración de estilo del item"""
        tab = QWidget()
        layout = QFormLayout(tab)
        
        # Destacar item
        self.highlight_checkbox = QCheckBox("Destacar este elemento")
        layout.addRow("", self.highlight_checkbox)
        
        # Color personalizado
        self.custom_color_picker = ColorPickerWithInput("#007bff")
        layout.addRow("Color personalizado:", self.custom_color_picker)
        
        return tab
    
    def connect_signals(self):
        """Conectar signals de cambios"""
        # Checkbox principal
        self.enabled_checkbox.toggled.connect(self.on_enabled_changed)
        
        # Tab básico - Section header
        self.eyebrow_input.textChanged.connect(self.on_config_changed)
        self.section_title_input.textChanged.connect(self.on_config_changed)
        self.section_description_input.textChanged.connect(self.on_config_changed)
        
        # Eyebrow styling
        self.eyebrow_color_widget.rainbow_changed.connect(self.on_config_changed)
        self.eyebrow_color_widget.color_changed.connect(self.on_config_changed)
        
        # Fuentes
        self.title_font_combo.currentTextChanged.connect(self.on_config_changed)
        self.text_font_combo.currentTextChanged.connect(self.on_config_changed)
        
        # Configuración del timeline
        self.orientation_combo.currentTextChanged.connect(self.on_config_changed)
        self.line_color_picker.color_changed.connect(self.on_config_changed)
        self.line_width_combo.currentTextChanged.connect(self.on_config_changed)
        self.spacing_combo.currentTextChanged.connect(self.on_config_changed)
        self.connector_combo.currentTextChanged.connect(self.on_config_changed)
        
        # Gestión de items
        self.add_item_btn.clicked.connect(self.add_item)
        self.delete_item_btn.clicked.connect(self.delete_item)
        self.duplicate_item_btn.clicked.connect(self.duplicate_item)
        self.move_up_btn.clicked.connect(self.move_item_up)
        self.move_down_btn.clicked.connect(self.move_item_down)
        self.items_list.currentRowChanged.connect(self.on_item_selection_changed)
        
        # Editor de item - Contenido
        self.title_input.textChanged.connect(self.on_item_content_changed)
        self.description_input.textChanged.connect(self.on_item_content_changed)
        self.date_input.textChanged.connect(self.on_item_content_changed)
        self.icon_input.textChanged.connect(self.on_item_content_changed)
        self.link_input.textChanged.connect(self.on_item_content_changed)
        
        # Editor de item - Estilo
        self.highlight_checkbox.toggled.connect(self.on_item_content_changed)
        self.custom_color_picker.color_changed.connect(self.on_item_content_changed)
    
    def on_enabled_changed(self, enabled):
        """Handler cuando se activa/desactiva el timeline"""
        self.config_data["enabled"] = enabled
        self.tabs.setEnabled(enabled)
        self.on_config_changed()
    
    def on_config_changed(self):
        """Handler cuando cambia alguna configuración"""
        self.update_config_data()
        self.config_changed.emit(self.config_data)
    
    def on_item_content_changed(self):
        """Handler cuando cambia el contenido del item actual"""
        if not self.timeline_items or self.current_item_index >= len(self.timeline_items):
            return
        
        current_item = self.timeline_items[self.current_item_index]
        
        # Actualizar datos de contenido
        current_item.data["content"]["title"] = self.title_input.text()
        current_item.data["content"]["description"] = self.description_input.toPlainText()
        current_item.data["content"]["date"] = self.date_input.text()
        current_item.data["content"]["icon"] = self.icon_input.text()
        current_item.data["content"]["link"] = self.link_input.text()
        
        # Actualizar datos de estilo
        current_item.data["style"]["highlight"] = self.highlight_checkbox.isChecked()
        current_item.data["style"]["custom_color"] = self.custom_color_picker.get_color()
        
        self.on_config_changed()
        
        # Actualizar lista si cambió el título
        self.update_items_list()
    
    def add_item(self):
        """Agregar nuevo item"""
        new_item = TimelineItem(f"Item {len(self.timeline_items) + 1}")
        self.timeline_items.append(new_item)
        self.update_items_list()
        self.items_list.setCurrentRow(len(self.timeline_items) - 1)
        self.on_config_changed()
    
    def delete_item(self):
        """Eliminar item seleccionado"""
        if len(self.timeline_items) <= 1:
            QMessageBox.warning(self, "Advertencia", "Debe haber al menos un elemento.")
            return
        
        current_row = self.items_list.currentRow()
        if current_row >= 0:
            reply = QMessageBox.question(
                self,
                "Confirmar eliminación",
                f"¿Eliminar el elemento '{self.timeline_items[current_row].name}'?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.timeline_items.pop(current_row)
                self.update_items_list()
                if current_row >= len(self.timeline_items):
                    current_row = len(self.timeline_items) - 1
                self.items_list.setCurrentRow(current_row)
                self.on_config_changed()
    
    def duplicate_item(self):
        """Duplicar item seleccionado"""
        current_row = self.items_list.currentRow()
        if current_row >= 0:
            original_item = self.timeline_items[current_row]
            
            # Crear nombre único
            base_name = original_item.name
            counter = 1
            new_name = f"{base_name} - Copia"
            while any(item.name == new_name for item in self.timeline_items):
                counter += 1
                new_name = f"{base_name} - Copia {counter}"
            
            # Duplicar item
            new_item = TimelineItem(new_name)
            new_item.data = {
                "content": original_item.data["content"].copy(),
                "style": original_item.data["style"].copy()
            }
            
            self.timeline_items.insert(current_row + 1, new_item)
            self.update_items_list()
            self.items_list.setCurrentRow(current_row + 1)
            self.on_config_changed()
    
    def move_item_up(self):
        """Mover item hacia arriba"""
        current_row = self.items_list.currentRow()
        if current_row > 0:
            self.timeline_items[current_row], self.timeline_items[current_row - 1] = \
                self.timeline_items[current_row - 1], self.timeline_items[current_row]
            self.update_items_list()
            self.items_list.setCurrentRow(current_row - 1)
            self.on_config_changed()
    
    def move_item_down(self):
        """Mover item hacia abajo"""
        current_row = self.items_list.currentRow()
        if current_row >= 0 and current_row < len(self.timeline_items) - 1:
            self.timeline_items[current_row], self.timeline_items[current_row + 1] = \
                self.timeline_items[current_row + 1], self.timeline_items[current_row]
            self.update_items_list()
            self.items_list.setCurrentRow(current_row + 1)
            self.on_config_changed()
    
    def update_items_list(self):
        """Actualizar la lista de items"""
        # Guardar selección actual
        current_row = self.items_list.currentRow()
        
        # Desconectar signal temporalmente
        self.items_list.currentRowChanged.disconnect()
        
        # Limpiar y repoblar
        self.items_list.clear()
        for item in self.timeline_items:
            display_name = item.data["content"]["title"] or f"Item {len(self.timeline_items)}"
            list_item = QListWidgetItem(display_name)
            self.items_list.addItem(list_item)
        
        # Restaurar selección si es válida
        if 0 <= current_row < len(self.timeline_items):
            self.items_list.setCurrentRow(current_row)
        
        # Reconectar signal
        self.items_list.currentRowChanged.connect(self.on_item_selection_changed)
        
        # Actualizar botones
        current_row = self.items_list.currentRow()
        self.delete_item_btn.setEnabled(len(self.timeline_items) > 1)
        self.duplicate_item_btn.setEnabled(current_row >= 0)
        self.move_up_btn.setEnabled(current_row > 0)
        self.move_down_btn.setEnabled(current_row >= 0 and current_row < len(self.timeline_items) - 1)
    
    def on_item_selection_changed(self, current_row):
        """Handler cuando cambia la selección de item"""
        if current_row >= 0 and current_row < len(self.timeline_items):
            # Evitar bucle infinito si ya estamos en ese item
            if self.current_item_index == current_row:
                return
                
            self.current_item_index = current_row
            self.update_item_editor()
    
    def update_item_editor(self):
        """Actualizar el editor con los datos del item actual"""
        if not self.timeline_items or self.current_item_index >= len(self.timeline_items):
            return
        
        current_item = self.timeline_items[self.current_item_index]
        data = current_item.data
        
        # Desconectar signals temporalmente para evitar loops
        self.disconnect_item_signals()
        
        # Contenido
        self.title_input.setText(data["content"]["title"])
        self.description_input.setPlainText(data["content"]["description"])
        self.date_input.setText(data["content"]["date"])
        self.icon_input.setText(data["content"]["icon"])
        self.link_input.setText(data["content"]["link"])
        
        # Estilo
        self.highlight_checkbox.setChecked(data["style"]["highlight"])
        self.custom_color_picker.set_color(data["style"]["custom_color"])
        
        # Reconectar signals
        self.connect_item_signals()
    
    def disconnect_item_signals(self):
        """Desconectar signals del item temporalmente"""
        try:
            self.title_input.textChanged.disconnect(self.on_item_content_changed)
            self.description_input.textChanged.disconnect(self.on_item_content_changed)
            self.date_input.textChanged.disconnect(self.on_item_content_changed)
            self.icon_input.textChanged.disconnect(self.on_item_content_changed)
            self.link_input.textChanged.disconnect(self.on_item_content_changed)
            self.highlight_checkbox.toggled.disconnect(self.on_item_content_changed)
            self.custom_color_picker.color_changed.disconnect(self.on_item_content_changed)
        except TypeError:
            # Ignorar si ya están desconectados
            pass
    
    def connect_item_signals(self):
        """Reconectar signals del item"""
        self.title_input.textChanged.connect(self.on_item_content_changed)
        self.description_input.textChanged.connect(self.on_item_content_changed)
        self.date_input.textChanged.connect(self.on_item_content_changed)
        self.icon_input.textChanged.connect(self.on_item_content_changed)
        self.link_input.textChanged.connect(self.on_item_content_changed)
        self.highlight_checkbox.toggled.connect(self.on_item_content_changed)
        self.custom_color_picker.color_changed.connect(self.on_item_content_changed)
    
    def update_config_data(self):
        """Actualizar los datos de configuración desde la UI"""
        # Básico - Section header
        self.config_data["basic"]["section_header"]["eyebrow"] = self.eyebrow_input.text()
        self.config_data["basic"]["section_header"]["title"] = self.section_title_input.text()
        self.config_data["basic"]["section_header"]["description"] = self.section_description_input.toPlainText()
        
        # Eyebrow styling
        self.config_data["basic"]["eyebrow_rainbow"] = self.eyebrow_color_widget.is_rainbow_enabled()
        self.config_data["basic"]["eyebrow_color"] = self.eyebrow_color_widget.get_color()
        
        # Fuentes
        self.config_data["basic"]["title_font"] = self.title_font_combo.get_font_family()
        self.config_data["basic"]["text_font"] = self.text_font_combo.get_font_family()
        
        # Timeline styling
        self.config_data["basic"]["timeline_style"]["orientation"] = self.orientation_combo.currentData() or self.orientation_combo.currentText()
        self.config_data["basic"]["timeline_style"]["line_color"] = self.line_color_picker.get_color()
        self.config_data["basic"]["timeline_style"]["line_width"] = self.line_width_combo.currentData() or 2
        self.config_data["basic"]["timeline_style"]["item_spacing"] = self.spacing_combo.currentData() or self.spacing_combo.currentText()
        self.config_data["basic"]["timeline_style"]["connector_style"] = self.connector_combo.currentData() or self.connector_combo.currentText()
        
        # Items
        self.config_data["items"] = []
        for item in self.timeline_items:
            self.config_data["items"].append({
                "name": item.name,
                "data": item.data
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
        icon_inputs = [
            'eyebrow_input', 'section_title_input', 'section_description_input',
            'title_input', 'description_input', 'date_input', 'icon_input', 'link_input'
        ]
        
        for input_name in icon_inputs:
            if hasattr(self, input_name):
                getattr(self, input_name).update_active_cdns(active_cdns)