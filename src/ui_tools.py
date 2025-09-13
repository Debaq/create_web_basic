from PySide6.QtWidgets import (
    QPushButton, QLineEdit, QHBoxLayout, QColorDialog, QComboBox, QCheckBox, QWidget,
    QVBoxLayout, QTabWidget, QScrollArea, QGridLayout, QListWidget, QListWidgetItem, QLabel, QDialog
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QColor




class MaterialIconsLoader:
    """Cargador aislado para iconos Material Symbols"""
    
    def __init__(self, json_path='material_icons.json'):
        self.json_path = json_path
        self.icons = []
        self.load_icons()
    
    def load_icons(self):
        """Cargar iconos desde JSON con estructura flexible"""
        import json
        import os
        
        try:
            if os.path.exists(self.json_path):
                with open(self.json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.icons = self._parse_json_structure(data)
            else:
                # Fallback con iconos básicos
                self.icons = self._get_fallback_icons()
        except (FileNotFoundError, json.JSONDecodeError):
            self.icons = self._get_fallback_icons()
    
    def _parse_json_structure(self, data):
        """Parsear diferentes estructuras de JSON"""
        if isinstance(data, list):
            # Estructura: ["icon1", "icon2"] o [{"name": "icon1"}, {"name": "icon2"}]
            icons = []
            for item in data:
                if isinstance(item, str):
                    icons.append({"name": item, "description": ""})
                elif isinstance(item, dict) and "name" in item:
                    icons.append({
                        "name": item["name"],
                        "description": item.get("description", "")
                    })
            return icons
        elif isinstance(data, dict):
            # Estructura: {"icons": [...]} o categorías
            if "icons" in data:
                return self._parse_json_structure(data["icons"])
            else:
                # Posibles categorías futuras
                icons = []
                for category, items in data.items():
                    if isinstance(items, list):
                        icons.extend(self._parse_json_structure(items))
                return icons
        return []
    
    def _get_fallback_icons(self):
        """Iconos básicos de fallback"""
        basic_icons = [
            "home", "search", "menu", "close", "arrow_forward", "arrow_back",
            "settings", "person", "email", "phone", "favorite", "star",
            "delete", "edit", "add", "remove", "check", "clear", "info",
            "warning", "error", "help", "visibility", "visibility_off"
        ]
        return [{"name": icon, "description": ""} for icon in basic_icons]
    
    def get_icons(self):
        """Obtener lista de iconos"""
        return self.icons
    
    def search_icons(self, query):
        """Buscar iconos por nombre"""
        if not query:
            return self.icons
        
        query = query.lower()
        return [
            icon for icon in self.icons 
            if query in icon["name"].lower() or query in icon.get("description", "").lower()
        ]


class IconPickerDialog(QDialog):
    """Diálogo para seleccionar iconos"""
    
    icon_selected = Signal(str)  # Emite el icono seleccionado
    
    def __init__(self, active_cdns=None, parent=None):
        super().__init__(parent)
        self.active_cdns = active_cdns or {}
        self.material_loader = MaterialIconsLoader()
        
        self.setWindowTitle("Seleccionar Icono")
        self.resize(700, 600)
        self.setMinimumSize(600, 500)
        #self.setFixedSize(500, 400)
        #self.setWindowModality(Qt.WindowModality.ApplicationModal)
        
        self.setup_ui()
        self.populate_emojis()
        self.populate_material_icons()
    
    def setup_ui(self):
        """Configurar la interfaz del diálogo"""
        layout = QVBoxLayout(self)
        
        # Tabs principales
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # Tab Emojis
        self.emoji_tab = self.create_emoji_tab()
        self.tabs.addTab(self.emoji_tab, "Emojis")
        
        # Tab Material Symbols (solo si está activo)
        if self.is_material_symbols_active():
            self.material_tab = self.create_material_tab()
            self.tabs.addTab(self.material_tab, "Material Symbols")
        
        # Botones
        buttons_layout = QHBoxLayout()
        self.cancel_btn = QPushButton("Cancelar")
        self.select_btn = QPushButton("Seleccionar")
        self.select_btn.setEnabled(False)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.cancel_btn)
        buttons_layout.addWidget(self.select_btn)
        
        layout.addLayout(buttons_layout)
        
        # Conectar signals
        self.cancel_btn.clicked.connect(self.close)
        self.select_btn.clicked.connect(self.select_current_icon)
    
    def create_emoji_tab(self):
        """Crear tab de emojis"""
        from PySide6.QtWidgets import QScrollArea, QGridLayout
        
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Búsqueda
        self.emoji_search = QLineEdit()
        self.emoji_search.setPlaceholderText("Buscar emoji...")
        self.emoji_search.textChanged.connect(self.filter_emojis)
        layout.addWidget(self.emoji_search)
        
        # Categorías
        self.emoji_categories = QComboBox()
        self.emoji_categories.addItem("Todas", "all")
        self.emoji_categories.addItem("Caras y emociones", "faces")
        self.emoji_categories.addItem("Objetos", "objects") 
        self.emoji_categories.addItem("Naturaleza", "nature")
        self.emoji_categories.addItem("Símbolos", "symbols")
        self.emoji_categories.addItem("Transporte", "transport")
        self.emoji_categories.currentTextChanged.connect(self.filter_emojis)
        layout.addWidget(self.emoji_categories)
        
        # Grid de emojis
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        self.emoji_grid_widget = QWidget()
        self.emoji_grid = QGridLayout(self.emoji_grid_widget)
        scroll.setWidget(self.emoji_grid_widget)
        
        layout.addWidget(scroll)
        
        return tab
    
    def create_material_tab(self):
        """Crear tab de Material Symbols"""
        from PySide6.QtWidgets import QListWidget, QListWidgetItem
        
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Búsqueda
        self.material_search = QLineEdit()
        self.material_search.setPlaceholderText("Buscar icono material...")
        self.material_search.textChanged.connect(self.filter_material_icons)
        layout.addWidget(self.material_search)
        
        # Lista de iconos
        self.material_list = QListWidget()
        self.material_list.itemClicked.connect(self.on_material_icon_clicked)
        layout.addWidget(self.material_list)
        
        return tab
    
    def populate_emojis(self):
        """Poblar grid de emojis por categorías"""
        self.emoji_data = {
            "faces": ["😀", "😃", "😄", "😁", "😅", "😂", "🤣", "😊", "😇", "🙂", "😉", "😌", "😍", "🥰", "😘", "😗", "☺️", "😚", "😙", "🥲", "😋", "😛", "😜", "🤪", "😝", "🤑", "🤗", "🤭", "🤫", "🤔", "🤐", "🤨", "😐", "😑", "😶", "😏", "😒", "🙄", "😬", "🤥", "😔", "😪", "🤤", "😴", "😷", "🤒", "🤕", "🤢", "🤮", "🤧", "🥵", "🥶", "🥴", "😵", "🤯", "🤠", "🥳", "😎", "🤓", "🧐"],
            "objects": ["📱", "💻", "🖥️", "⌨️", "🖱️", "📺", "📻", "⏰", "📞", "☎️", "📟", "📠", "🔌", "🔋", "💡", "🔦", "🕯️", "🗑️", "🛒", "💰", "💳", "💎", "⚖️", "🔧", "🔨", "⚒️", "🛠️", "⛏️", "🔩", "⚙️", "⛓️", "🔫", "💣", "🔪", "🗡️", "⚔️", "🛡️", "🎯", "🏹", "🎣", "🥄", "🍴", "🔑", "🗝️"],
            "nature": ["🌱", "🌿", "☘️", "🍀", "🌾", "🌳", "🌲", "🌴", "🌵", "🌸", "🌺", "🌻", "🌹", "🥀", "🌷", "💐", "🌼", "🌪️", "🔥", "💧", "🌊", "⭐", "🌟", "💫", "✨", "☀️", "🌤️", "⛅", "🌥️", "☁️", "🌦️", "🌧️", "⛈️", "🌩️", "❄️", "☃️", "⛄", "🌨️", "💨", "🌈", "☂️", "☔", "⚡", "🌙", "🌛", "🌜", "🌚", "🌝", "🌞"],
            "symbols": ["❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "💔", "❣️", "💕", "💞", "💓", "💗", "💖", "💘", "💝", "💟", "☮️", "✝️", "☪️", "🕉️", "☸️", "✡️", "🔯", "🕎", "☯️", "☦️", "🛐", "⛎", "♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓", "🆔", "⚛️", "🈴", "☢️", "☣️", "📴", "📳"],
            "transport": ["🚗", "🚕", "🚙", "🚌", "🚎", "🏎️", "🚓", "🚑", "🚒", "🚐", "🚚", "🚛", "🚜", "🛻", "🚘", "🚖", "🛺", "🚲", "🛵", "🏍️", "🛴", "✈️", "🛩️", "🛫", "🛬", "💺", "🚁", "🚟", "🚠", "🚡", "🛰️", "🚀", "🛸", "🚂", "🚃", "🚄", "🚅", "🚆", "🚇", "🚈", "🚉", "🚊", "🚝", "🚞", "🚋", "🚌", "🚍", "🚎", "🚐", "🚑", "🚒", "🚓", "🚔", "🚕", "🚖", "🚗", "🚘", "🚙", "🚚", "🚛", "🚜"]
        }
        
        self.current_emoji_selection = None
    
    def populate_material_icons(self):
        """Poblar lista de iconos Material"""
        if not hasattr(self, 'material_list'):
            return
            
        self.material_list.clear()
        icons = self.material_loader.get_icons()
        
        for icon in icons:
            item = QListWidgetItem(icon["name"])
            if icon.get("description"):
                item.setToolTip(icon["description"])
            self.material_list.addItem(item)
    
    def filter_emojis(self):
        """Filtrar emojis por búsqueda y categoría"""
        # Limpiar grid actual
        self.clear_emoji_grid()
        
        search_text = self.emoji_search.text().lower()
        category = self.emoji_categories.currentData()
        
        # Obtener emojis a mostrar
        if category == "all":
            emojis_to_show = []
            for cat_emojis in self.emoji_data.values():
                emojis_to_show.extend(cat_emojis)
        else:
            emojis_to_show = self.emoji_data.get(category, [])
        
        # Filtrar por búsqueda (por ahora solo mostrar todos)
        # TODO: Implementar búsqueda real si se necesita
        
        # Mostrar emojis en grid
        self.display_emojis_in_grid(emojis_to_show)
    
    def clear_emoji_grid(self):
        """Limpiar grid de emojis"""
        while self.emoji_grid.count():
            item = self.emoji_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
    def display_emojis_in_grid(self, emojis):
        """Mostrar emojis en el grid"""
        from PySide6.QtCore import Qt
        
        cols = 8
        for i, emoji in enumerate(emojis):
            row = i // cols
            col = i % cols
            
            emoji_btn = QPushButton(emoji)
            emoji_btn.setFixedSize(40, 40)
            emoji_btn.setStyleSheet("font-size: 20px; border: 1px solid #ddd;")
            emoji_btn.clicked.connect(lambda checked, e=emoji: self.on_emoji_clicked(e))
            
            self.emoji_grid.addWidget(emoji_btn, row, col)
    
    def filter_material_icons(self):
        """Filtrar iconos Material por búsqueda"""
        search_text = self.material_search.text()
        filtered_icons = self.material_loader.search_icons(search_text)
        
        self.material_list.clear()
        for icon in filtered_icons:
            item = QListWidgetItem(icon["name"])
            if icon.get("description"):
                item.setToolTip(icon["description"])
            self.material_list.addItem(item)
    
    def on_emoji_clicked(self, emoji):
        """Handler cuando se hace click en un emoji"""
        self.current_selection = emoji
        self.select_btn.setEnabled(True)
        
        # Opcional: resaltar selección visual
        self.highlight_selection()
    
    def on_material_icon_clicked(self, item):
        """Handler cuando se hace click en un icono Material"""
        self.current_selection = item.text()
        self.select_btn.setEnabled(True)
    
    def highlight_selection(self):
        """Resaltar selección actual (opcional)"""
        # TODO: Implementar resaltado visual si se desea
        pass
    
    def select_current_icon(self):
        """Seleccionar el icono actual y cerrar"""
        if hasattr(self, 'current_selection') and self.current_selection:
            self.icon_selected.emit(self.current_selection)
            self.close()
    
    def is_material_symbols_active(self):
        """Verificar si Material Symbols está activo en CDNs"""
        material_keys = ["material_symbols", "material_symbols_rounded", "material_symbols_sharp"]
        return any(
            self.active_cdns.get(key, {}).get("enabled", False) 
            for key in material_keys
        )


class IconPickerWidget(QHBoxLayout):
    """Widget principal para selección de iconos"""
    
    icon_changed = Signal(str)  # Emite el icono seleccionado
    
    def __init__(self, initial_icon="", active_cdns=None, parent=None):
        super().__init__()
        
        self.active_cdns = active_cdns or {}
        self.current_icon = initial_icon
        
        # Botón para abrir selector
        self.picker_button = QPushButton("🔍")
        self.picker_button.setFixedSize(40, 40)
        self.picker_button.setToolTip("Seleccionar icono")
        self.addWidget(self.picker_button)
        
        # Input de texto para edición manual
        self.icon_input = QLineEdit(initial_icon)
        self.icon_input.setPlaceholderText("emoji o nombre_icono")
        self.icon_input.setMaximumWidth(150)
        self.addWidget(self.icon_input)
        
        # Preview del icono
        self.preview_label = QLabel(initial_icon if initial_icon and len(initial_icon) <= 2 else "")
        self.preview_label.setFixedSize(30, 30)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet("border: 1px solid #ddd; border-radius: 4px; font-size: 16px;")
        self.addWidget(self.preview_label)
        
        # Conectar signals
        self.picker_button.clicked.connect(self.open_picker_dialog)
        self.icon_input.textChanged.connect(self.on_manual_input_changed)
        
        self.update_preview()
    
    def open_picker_dialog(self):
        """Abrir diálogo de selección de iconos"""
        dialog = IconPickerDialog(self.active_cdns, self.picker_button.window())
        dialog.icon_selected.connect(self.on_icon_selected)
        dialog.show()
    
    def on_icon_selected(self, icon):
        """Handler cuando se selecciona un icono del diálogo"""
        self.current_icon = icon
        self.icon_input.setText(icon)
        self.update_preview()
        self.icon_changed.emit(icon)
    
    def on_manual_input_changed(self, text):
        """Handler cuando cambia el input manual"""
        self.current_icon = text
        self.update_preview()
        self.icon_changed.emit(text)
    
    def update_preview(self):
        """Actualizar preview del icono"""
        if self.current_icon and len(self.current_icon) <= 2:
            # Es probablemente un emoji, mostrarlo
            self.preview_label.setText(self.current_icon)
        else:
            # Es texto o icono material, no mostrar preview
            self.preview_label.setText("")
    
    def get_icon(self):
        """Obtener icono actual"""
        return self.current_icon
    
    def set_icon(self, icon):
        """Establecer icono programáticamente"""
        self.current_icon = icon
        self.icon_input.setText(icon)
        self.update_preview()
    
    def update_active_cdns(self, active_cdns):
        """Actualizar CDNs activos"""
        self.active_cdns = active_cdns

        
class ColorPickerWidget(QPushButton):
    """Widget reutilizable para selección de colores"""
    
    color_changed = Signal(str)  # Emite el color en formato hex
    
    def __init__(self, initial_color="#000000", parent=None):
        super().__init__(parent)
        self.color_hex = initial_color
        self.setFixedSize(40, 40)
        self.update_button_style()
        self.clicked.connect(self.choose_color)
    
    def update_button_style(self):
        """Actualizar el estilo del botón con el color actual"""
        self.setStyleSheet(
            f"background-color: {self.color_hex}; "
            f"border: 1px solid #ccc; "
            f"border-radius: 4px;"
        )
    
    def choose_color(self):
        """Abrir selector de color"""
        color = QColorDialog.getColor(QColor(self.color_hex), self, "Seleccionar color")
        
        if color.isValid():
            self.color_hex = color.name()
            self.update_button_style()
            self.color_changed.emit(self.color_hex)
    
    def set_color(self, color_hex):
        """Establecer color programáticamente"""
        if color_hex.startswith('#') and len(color_hex) == 7:
            self.color_hex = color_hex
            self.update_button_style()
    
    def get_color(self):
        """Obtener color actual"""
        return self.color_hex


class ColorPickerWithInput(QHBoxLayout):
    """Layout combinado con color picker y input de texto"""
    
    color_changed = Signal(str)
    
    def __init__(self, initial_color="#000000", parent=None):
        super().__init__()
        
        # Color picker
        self.color_picker = ColorPickerWidget(initial_color)
        self.addWidget(self.color_picker)
        
        # Input de texto
        self.color_input = QLineEdit(initial_color)
        self.color_input.setPlaceholderText("#RRGGBB")
        self.color_input.setMaximumWidth(80)
        self.addWidget(self.color_input)
        
        # Conectar signals
        self.color_picker.color_changed.connect(self.on_picker_changed)
        self.color_input.textChanged.connect(self.on_input_changed)
    
    def on_picker_changed(self, color_hex):
        """Cuando cambia el color desde el picker"""
        self.color_input.setText(color_hex)
        self.color_changed.emit(color_hex)
    
    def on_input_changed(self, text):
        """Cuando cambia el texto del input"""
        if text.startswith('#') and len(text) == 7:
            try:
                int(text[1:], 16)  # Validar hex
                self.color_picker.set_color(text)
                self.color_changed.emit(text)
            except ValueError:
                pass
    
    def set_color(self, color_hex):
        """Establecer color programáticamente"""
        self.color_picker.set_color(color_hex)
        self.color_input.setText(color_hex)
    
    def get_color(self):
        """Obtener color actual"""
        return self.color_picker.get_color()


class FontComboBox(QComboBox):
    """ComboBox con fuentes del sistema y CDN activas"""
    
    def __init__(self, active_fonts=None, parent=None):
        super().__init__(parent)
        self.active_fonts = active_fonts or []
        self.populate_fonts()
    
    def populate_fonts(self):
        """Poblar el combo con fuentes disponibles"""
        # Fuentes del sistema
        system_fonts = [
            ("Arial", "Arial, sans-serif"),
            ("Helvetica", "Helvetica, sans-serif"),
            ("Times New Roman", "Times New Roman, serif"),
            ("Georgia", "Georgia, serif"),
            ("Courier New", "Courier New, monospace"),
            ("Verdana", "Verdana, sans-serif"),
            ("Tahoma", "Tahoma, sans-serif"),
            ("system-ui", "system-ui, sans-serif")
        ]
        
        # Agregar fuentes del sistema
        for display_name, css_value in system_fonts:
            self.addItem(display_name, css_value)
        
        # Agregar separador si hay fuentes de CDN
        if self.active_fonts:
            self.insertSeparator(self.count())
        
        # Fuentes de Google Fonts (solo las activas)
        google_fonts = {
            "google_fonts_inter": ("Inter", "Inter, sans-serif"),
            "google_fonts_roboto": ("Roboto", "Roboto, sans-serif"),
            "google_fonts_poppins": ("Poppins", "Poppins, sans-serif"),
            "google_fonts_montserrat": ("Montserrat", "Montserrat, sans-serif")
        }
        
        # Agregar solo las fuentes activas del CDN
        for font_key in self.active_fonts:
            if font_key in google_fonts:
                display_name, css_value = google_fonts[font_key]
                self.addItem(f"{display_name} (Google)", css_value)
    
    def update_active_fonts(self, active_fonts):
        """Actualizar fuentes activas y repoblar el combo"""
        current_selection = self.currentData()
        self.active_fonts = active_fonts
        self.clear()
        self.populate_fonts()
        
        # Restaurar selección si es posible
        if current_selection:
            for i in range(self.count()):
                if self.itemData(i) == current_selection:
                    self.setCurrentIndex(i)
                    break
    
    def get_font_family(self):
        """Obtener la familia de fuente CSS actual"""
        return self.currentData() or "system-ui, sans-serif"
    
    def set_font_family(self, css_family):
        """Establecer fuente por valor CSS"""
        for i in range(self.count()):
            if self.itemData(i) == css_family:
                self.setCurrentIndex(i)
                return
        # Si no se encuentra, usar la primera opción
        self.setCurrentIndex(0)



class RainbowColorWidget(QWidget):
    """Widget para activar colores arcoíris aleatorios en eyebrows"""
    
    rainbow_changed = Signal(bool)
    color_changed = Signal(str)
    
    def __init__(self, initial_color="#000000", parent=None):
        super().__init__(parent)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Checkbox para activar arcoíris
        self.rainbow_checkbox = QCheckBox("Colores arcoíris")
        layout.addWidget(self.rainbow_checkbox)
        
        # Color picker normal (se desactiva con arcoíris)
        self.color_picker = ColorPickerWidget(initial_color)
        layout.addWidget(self.color_picker)
        
        # Input de texto
        self.color_input = QLineEdit(initial_color)
        self.color_input.setPlaceholderText("#RRGGBB")
        self.color_input.setMaximumWidth(80)
        layout.addWidget(self.color_input)
        
        # Conectar signals
        self.rainbow_checkbox.toggled.connect(self.on_rainbow_toggled)
        self.color_picker.color_changed.connect(self.on_picker_changed)
        self.color_input.textChanged.connect(self.on_input_changed)
    
    def on_rainbow_toggled(self, enabled):
        """Cuando se activa/desactiva el arcoíris"""
        self.color_picker.setEnabled(not enabled)
        self.color_input.setEnabled(not enabled)
        self.rainbow_changed.emit(enabled)
    
    def on_picker_changed(self, color_hex):
        """Cuando cambia el color desde el picker"""
        self.color_input.setText(color_hex)
        self.color_changed.emit(color_hex)
    
    def on_input_changed(self, text):
        """Cuando cambia el texto del input"""
        if text.startswith('#') and len(text) == 7:
            try:
                int(text[1:], 16)  # Validar hex
                self.color_picker.set_color(text)
                self.color_changed.emit(text)
            except ValueError:
                pass
    
    def is_rainbow_enabled(self):
        """Verificar si está activado el arcoíris"""
        return self.rainbow_checkbox.isChecked()
    
    def set_rainbow_enabled(self, enabled):
        """Activar/desactivar arcoíris"""
        self.rainbow_checkbox.setChecked(enabled)
    
    def get_color(self):
        """Obtener color actual"""
        return self.color_picker.get_color()
    
    def set_color(self, color_hex):
        """Establecer color"""
        self.color_picker.set_color(color_hex)
        self.color_input.setText(color_hex)

