import json
import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QTextEdit, QCheckBox, QComboBox, QLabel, QTabWidget,
    QPushButton, QGridLayout, QColorDialog, QSizePolicy
)

from PySide6.QtWidgets import QMessageBox, QInputDialog

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor


class ColorButton(QPushButton):
    """Botón para seleccionar colores"""
    def __init__(self, color_hex, tooltip_text, parent=None):
        super().__init__(parent)
        self.color_hex = color_hex
        self.setFixedSize(40, 40)
        self.setStyleSheet(f"background-color: {color_hex}; border: 1px solid #ccc; border-radius: 4px;")
        self.setToolTip(tooltip_text)


class GeneralConfigPanel(QWidget):
    """Panel de configuración general del sitio"""
    
    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Datos de configuración
        self.config_data = {
            "general": {
                "title": "Mi Sitio Web",
                "description": "Descripción del sitio web",
                "lang": "es",
                "charset": "UTF-8",
                "favicon": ""


            },
            "meta": {
                "keywords": "",
                "author": "",
                "canonical_url": "",
                "robots": "index,follow"
            },
            "og": {
                "title": "",
                "description": "",
                "image": "",
                "type": "website"
            },
            "twitter": {
                "card": "summary",
                "site": "",
                "creator": ""
            },
            
            "colors": {},
            "cdns": {},
            "scripts": {
                "head": "",
                "body": ""
            }
        }
        
        # Cargar CDNs predeterminados
        self.load_default_cdns()
        
        # Cargar presets de colores
        self.load_color_presets()
        self.preset_combo = None
        self.save_preset_btn = None

        # Botones de color
        self.color_buttons = {}
        self.color_inputs = {}
        
        self.setup_ui()
        self.connect_signals()
    
    def load_default_cdns(self):
        """Cargar CDNs predeterminados desde JSON"""
        try:
            with open('default_cdns.json', 'r', encoding='utf-8') as f:
                default_cdns = json.load(f)
                
            # Inicializar CDNs con valores predeterminados
            for cdn_key, cdn_data in default_cdns.items():
                self.config_data["cdns"][cdn_key] = {
                    "enabled": cdn_data.get("default_enabled", False),
                    "url": cdn_data["url"],
                    "type": cdn_data["type"]  # "css" o "js"
                }
                
        except (FileNotFoundError, json.JSONDecodeError):
            # Fallback si no existe el JSON o está mal formado
            self.config_data["cdns"] = {
                "bootstrap": {
                    "enabled": True,  # Bootstrap siempre activado
                    "url": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css",
                    "type": "css"
                },
                "bootstrap_js": {
                    "enabled": True,
                    "url": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js",
                    "type": "js"
                }
            }
    
    def setup_ui(self):
        """Configurar la interfaz"""
        layout = QVBoxLayout(self)
        
        # Crear tabs para organizar la configuración
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Tab 1: Información básica
        tabs.addTab(self.create_basic_info_tab(), "Básico")
        
        # Tab 2: Meta y SEO
        tabs.addTab(self.create_meta_seo_tab(), "Meta & SEO")
        
        # Tab 3: Redes Sociales
        tabs.addTab(self.create_social_tab(), "Redes Sociales")
        
        # Tab 4: Colores
        tabs.addTab(self.create_colors_tab(), "Colores")
        
        # Tab 5: CDN Resources
        tabs.addTab(self.create_cdn_tab(), "CDN Resources")
        
        # Tab 6: Scripts Personalizados
        tabs.addTab(self.create_scripts_tab(), "Scripts")
  
    def create_basic_info_tab(self):
        """Tab de información básica"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Grid para organizar los campos
        form_grid = QGridLayout()
        
        # Título del sitio
        form_grid.addWidget(QLabel("Título del sitio:"), 0, 0)
        self.title_edit = QLineEdit(self.config_data["general"]["title"])
        form_grid.addWidget(self.title_edit, 0, 1)
        
        # Descripción
        form_grid.addWidget(QLabel("Descripción:"), 1, 0)
        self.description_edit = QTextEdit(self.config_data["general"]["description"])
        self.description_edit.setMaximumHeight(80)
        form_grid.addWidget(self.description_edit, 1, 1)
        
        # Idioma
        form_grid.addWidget(QLabel("Idioma:"), 2, 0)
        self.lang_combo = QComboBox()
        languages = [("es", "Español"), ("en", "English"), ("fr", "Français"), 
                    ("de", "Deutsch"), ("pt", "Português"), ("it", "Italiano")]
        for code, name in languages:
            self.lang_combo.addItem(name, code)
        
        # Seleccionar idioma actual
        current_lang = self.config_data["general"]["lang"]
        for i in range(self.lang_combo.count()):
            if self.lang_combo.itemData(i) == current_lang:
                self.lang_combo.setCurrentIndex(i)
                break
        
        form_grid.addWidget(self.lang_combo, 2, 1)
        
        # Charset
        form_grid.addWidget(QLabel("Codificación:"), 3, 0)
        self.charset_combo = QComboBox()
        self.charset_combo.addItems(["UTF-8", "ISO-8859-1", "Windows-1252"])
        self.charset_combo.setCurrentText(self.config_data["general"]["charset"])
        form_grid.addWidget(self.charset_combo, 3, 1)
        

        form_grid.addWidget(QLabel("Favicon:"), 4, 0)
        self.favicon_edit = QLineEdit(self.config_data["general"]["favicon"])
        self.favicon_edit.setPlaceholderText("https://ejemplo.com/favicon.ico")
        form_grid.addWidget(self.favicon_edit, 4, 1)

        layout.addLayout(form_grid)
        layout.addStretch()
        
        return tab



    def load_color_presets(self):
        """Cargar presets de colores desde JSON"""
        self.color_presets = {}
        
        # Cargar presets predeterminados
        try:
            with open('presets_color.json', 'r', encoding='utf-8') as f:
                self.color_presets.update(json.load(f))
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        
        # Cargar presets custom
        try:
            with open('custom_presets_color.json', 'r', encoding='utf-8') as f:
                self.color_presets.update(json.load(f))
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        
        # Si no hay colores configurados, aplicar el primer preset disponible
        if not self.config_data["colors"] and self.color_presets:
            first_preset_name = list(self.color_presets.keys())[0]
            self.config_data["colors"] = self.color_presets[first_preset_name].copy()

    def apply_color_preset(self, preset_name):
        """Aplicar preset de colores"""
        if preset_name == "Custom" or preset_name not in self.color_presets:
            return
        
        # Bandera para evitar que se active on_any_color_changed
        self._applying_preset = True
        
        preset = self.color_presets[preset_name]
        for color_key, color_value in preset.items():
            if color_key in self.config_data["colors"]:
                self.config_data["colors"][color_key] = color_value
                
                # Actualizar UI
                if color_key in self.color_buttons:
                    btn = self.color_buttons[color_key]
                    btn.setStyleSheet(f"background-color: {color_value}; border: 1px solid #ccc; border-radius: 4px;")
                    
                if color_key in self.color_inputs:
                    self.color_inputs[color_key].setText(color_value)
        
        # Quitar bandera
        self._applying_preset = False
        
        # Desactivar botón guardar
        if self.save_preset_btn:
            self.save_preset_btn.setEnabled(False)
        
        self.on_config_changed()

    def on_any_color_changed(self):
        """Llamar cuando se modifica cualquier color"""
        # No hacer nada si estamos aplicando un preset
        if hasattr(self, '_applying_preset') and self._applying_preset:
            return
            
        if self.preset_combo and self.preset_combo.currentText() != "Custom":
            self.preset_combo.setCurrentText("Custom")
            if self.save_preset_btn:
                self.save_preset_btn.setEnabled(True)

    def save_custom_preset(self):
        """Guardar preset personalizado"""
        name, ok = QInputDialog.getText(self, "Guardar Preset", "Nombre del preset:")
        if ok and name.strip():
            name = name.strip()
            
            # Cargar presets custom existentes
            custom_presets = {}
            try:
                with open('custom_presets_color.json', 'r', encoding='utf-8') as f:
                    custom_presets = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                pass
            
            # Agregar nuevo preset
            custom_presets[name] = self.config_data["colors"].copy()
            
            # Guardar
            try:
                with open('custom_presets_color.json', 'w', encoding='utf-8') as f:
                    json.dump(custom_presets, f, indent=2, ensure_ascii=False)
                
                # Actualizar combo
                self.color_presets[name] = self.config_data["colors"].copy()
                self.preset_combo.addItem(name)
                self.preset_combo.setCurrentText(name)
                self.save_preset_btn.setEnabled(False)
                
            except Exception as e:
                QMessageBox.warning(self, "Error", f"No se pudo guardar el preset: {e}")

    def create_meta_seo_tab(self):
        """Tab de meta tags y SEO"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        form_layout = QFormLayout()
        
        # Keywords
        self.keywords_edit = QLineEdit(self.config_data["meta"]["keywords"])
        self.keywords_edit.setPlaceholderText("palabra1, palabra2, palabra3")
        form_layout.addRow("Palabras clave:", self.keywords_edit)
        
        # Author
        self.author_edit = QLineEdit(self.config_data["meta"]["author"])
        form_layout.addRow("Autor:", self.author_edit)
        
        # Canonical URL
        self.canonical_edit = QLineEdit(self.config_data["meta"]["canonical_url"])
        self.canonical_edit.setPlaceholderText("https://www.ejemplo.com/")
        form_layout.addRow("URL Canónica:", self.canonical_edit)
        
        # Robots
        robots_layout = QHBoxLayout()
        self.robots_index = QCheckBox("Indexar")
        self.robots_follow = QCheckBox("Seguir enlaces")
        self.robots_noarchive = QCheckBox("No archivar")
        
        current_robots = self.config_data["meta"]["robots"]
        self.robots_index.setChecked("index" in current_robots)
        self.robots_follow.setChecked("follow" in current_robots)
        self.robots_noarchive.setChecked("noarchive" in current_robots)
        
        robots_layout.addWidget(self.robots_index)
        robots_layout.addWidget(self.robots_follow)
        robots_layout.addWidget(self.robots_noarchive)
        form_layout.addRow("Robots:", robots_layout)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        return tab
    
    def create_social_tab(self):
        """Tab de redes sociales (Open Graph y Twitter)"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Open Graph
        og_group = QGroupBox("Open Graph (Facebook, LinkedIn)")
        og_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        og_layout = QFormLayout(og_group)
        
        self.og_title = QLineEdit(self.config_data["og"]["title"])
        self.og_title.setPlaceholderText("Título para redes sociales")
        og_layout.addRow("OG Título:", self.og_title)
        
        self.og_description = QTextEdit(self.config_data["og"]["description"])
        self.og_description.setMaximumHeight(60)
        og_layout.addRow("OG Descripción:", self.og_description)
        
        self.og_image = QLineEdit(self.config_data["og"]["image"])
        self.og_image.setPlaceholderText("https://ejemplo.com/imagen.jpg")
        og_layout.addRow("OG Imagen:", self.og_image)
        
        self.og_type = QComboBox()
        self.og_type.addItems(["website", "article", "profile", "book"])
        self.og_type.setCurrentText(self.config_data["og"]["type"])
        og_layout.addRow("OG Tipo:", self.og_type)
        
        layout.addWidget(og_group)
        
        # Twitter Cards
        twitter_group = QGroupBox("Twitter Cards")
        twitter_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        twitter_layout = QFormLayout(twitter_group)
        
        self.twitter_card = QComboBox()
        self.twitter_card.addItems(["summary", "summary_large_image", "app", "player"])
        self.twitter_card.setCurrentText(self.config_data["twitter"]["card"])
        twitter_layout.addRow("Tipo de tarjeta:", self.twitter_card)
        
        self.twitter_site = QLineEdit(self.config_data["twitter"]["site"])
        self.twitter_site.setPlaceholderText("@usuario_sitio")
        twitter_layout.addRow("Usuario del sitio:", self.twitter_site)
        
        self.twitter_creator = QLineEdit(self.config_data["twitter"]["creator"])
        self.twitter_creator.setPlaceholderText("@usuario_creador")
        twitter_layout.addRow("Usuario creador:", self.twitter_creator)
        
        layout.addWidget(twitter_group)
        layout.addStretch()
        
        return tab

    def create_colors_tab(self):
        """Tab de configuración de colores"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Información
        info_label = QLabel("Configura los colores principales del sitio:")
        layout.addWidget(info_label)
        
        # Panel de presets
        presets_layout = QHBoxLayout()

        self.preset_combo = QComboBox()
        self.preset_combo.addItem("Custom")
        for preset_name in self.color_presets.keys():
            self.preset_combo.addItem(preset_name)
        self.preset_combo.currentTextChanged.connect(self.apply_color_preset)

        self.save_preset_btn = QPushButton("Guardar")
        self.save_preset_btn.setEnabled(False)
        self.save_preset_btn.clicked.connect(self.save_custom_preset)

        presets_layout.addWidget(QLabel("Preset:"))
        presets_layout.addWidget(self.preset_combo)
        presets_layout.addWidget(self.save_preset_btn)
        presets_layout.addStretch()

        layout.addLayout(presets_layout)


        # Grid de colores
        colors_grid = QGridLayout()
        
        # Definir colores con sus descripciones
        color_config = [
            ("primary", "Primario", "Color principal del sitio"),
            ("secondary", "Secundario", "Color secundario"),
            ("success", "Éxito", "Verde para mensajes de éxito"),
            ("danger", "Peligro", "Rojo para errores"),
            ("warning", "Advertencia", "Amarillo para advertencias"),
            ("info", "Información", "Azul para información"),
            ("light", "Claro", "Color de fondo claro"),
            ("dark", "Oscuro", "Color de texto oscuro")
        ]
        
        row = 0
        for color_key, label, description in color_config:
            current_color = self.config_data["colors"].get(color_key, "#000000")
            
            # Label
            color_label = QLabel(label)
            colors_grid.addWidget(color_label, row, 0)
            
            # Botón de color
            btn = ColorButton(current_color, description)
            btn.clicked.connect(lambda _=False, key=color_key: self.choose_color(key))
            self.color_buttons[color_key] = btn
            colors_grid.addWidget(btn, row, 1)
            
            # Input de texto
            edit = QLineEdit(current_color)
            edit.setPlaceholderText("#RRGGBB")
            edit.textChanged.connect(lambda text, key=color_key: self.on_color_text_changed(key, text))
            self.color_inputs[color_key] = edit
            colors_grid.addWidget(edit, row, 2)
            
            # Descripción
            desc = QLabel(description)
            colors_grid.addWidget(desc, row, 3)
            
            row += 1
        
        layout.addLayout(colors_grid)
        layout.addStretch()
        
        return tab
    
    def choose_color(self, color_key):
        """Abrir selector de color"""
        current_color = self.config_data["colors"].get(color_key, "#000000")
        color = QColorDialog.getColor(QColor(), self, "Seleccionar color")

        
        if color.isValid():
            color_hex = color.name()
            self.config_data["colors"][color_key] = color_hex
            
            # Actualizar UI
            btn = self.color_buttons[color_key]
            btn.color_hex = color_hex
            btn.setStyleSheet(f"background-color: {color_hex}; border: 1px solid #ccc; border-radius: 4px;")
            
            edit = self.color_inputs[color_key]
            edit.setText(color_hex)
            
            self.on_config_changed()
            self.on_any_color_changed()

    
    def on_color_text_changed(self, color_key, text):
        """Handler para cambio manual del color"""
        if text.startswith('#') and len(text) == 7:
            try:
                int(text[1:], 16)  # Validar hex
                self.config_data["colors"][color_key] = text
                
                # Actualizar botón
                btn = self.color_buttons[color_key]
                btn.color_hex = text
                btn.setStyleSheet(f"background-color: {text}; border: 1px solid #ccc; border-radius: 4px;")
                
                self.on_config_changed()
            except ValueError:
                pass
        self.on_any_color_changed()
    
    def create_cdn_tab(self):
        """Tab de CDN Resources"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Información
        info_label = QLabel("Configura los CDNs externos:")
        layout.addWidget(info_label)
        
        # Grid para CDNs
        cdn_grid = QGridLayout()
        
        # Crear controles para cada CDN
        self.cdn_checkboxes = {}
        self.cdn_url_edits = {}
        
        row = 0
        for cdn_key, cdn_data in self.config_data["cdns"].items():
            # Checkbox
            checkbox = QCheckBox()
            checkbox.setChecked(cdn_data["enabled"])
            
            # Bootstrap debe estar siempre activado
            if cdn_key in ["bootstrap", "bootstrap_js"]:
                checkbox.setEnabled(False)
                checkbox.setToolTip("Bootstrap es obligatorio")
            
            self.cdn_checkboxes[cdn_key] = checkbox
            cdn_grid.addWidget(checkbox, row, 0)
            
            # Nombre del CDN
            name_label = QLabel(self.get_cdn_display_name(cdn_key))
            cdn_grid.addWidget(name_label, row, 1)
            
            # URL
            url_edit = QLineEdit(cdn_data["url"])
            url_edit.setPlaceholderText("URL del CDN")
            self.cdn_url_edits[cdn_key] = url_edit
            cdn_grid.addWidget(url_edit, row, 2)
            
            row += 1
        
        layout.addLayout(cdn_grid)
        layout.addStretch()
        
        return tab
    def create_scripts_tab(self):
        """Tab de scripts personalizados"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Scripts en head
        head_group = QGroupBox("Scripts en <head>")
        head_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        head_layout = QVBoxLayout(head_group)
        
        self.head_scripts = QTextEdit(self.config_data["scripts"]["head"])
        self.head_scripts.setPlaceholderText("<script>\n// Tu código JavaScript aquí\n</script>")
        self.head_scripts.setMaximumHeight(150)
        head_layout.addWidget(self.head_scripts)
        
        layout.addWidget(head_group)
        
        # Scripts en body
        body_group = QGroupBox("Scripts antes de </body>")
        body_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        body_layout = QVBoxLayout(body_group)
        
        self.body_scripts = QTextEdit(self.config_data["scripts"]["body"])
        self.body_scripts.setPlaceholderText("<script>\n// Tu código JavaScript aquí\n</script>")
        self.body_scripts.setMaximumHeight(150)
        body_layout.addWidget(self.body_scripts)
        
        layout.addWidget(body_group)
        layout.addStretch()
        
        return tab
    
    def get_cdn_display_name(self, cdn_key):
        """Obtener nombre amigable para mostrar"""
        names = {
            "bootstrap": "Bootstrap CSS",
            "bootstrap_js": "Bootstrap JavaScript",
            "popper": "Popper.js",
            "material_symbols": "Material Symbols Outlined",
            "material_symbols_rounded": "Material Symbols Rounded", 
            "material_symbols_sharp": "Material Symbols Sharp",
            "chartjs": "Chart.js (para futuro)",
            "google_fonts_inter": "Google Fonts - Inter",
            "google_fonts_roboto": "Google Fonts - Roboto",
            "google_fonts_poppins": "Google Fonts - Poppins",
            "google_fonts_montserrat": "Google Fonts - Montserrat",
            "sweetalert2": "SweetAlert2 JavaScript",
            "sweetalert2_css": "SweetAlert2 CSS",
            "aos": "AOS - Animate on Scroll",
            "aos_css": "AOS CSS"
        }
        return names.get(cdn_key, cdn_key.replace("_", " ").title())
    
    def connect_signals(self):
        """Conectar signals de cambios"""
        # Información básica
        self.title_edit.textChanged.connect(self.on_config_changed)
        self.description_edit.textChanged.connect(self.on_config_changed)
        self.lang_combo.currentTextChanged.connect(self.on_config_changed)
        self.charset_combo.currentTextChanged.connect(self.on_config_changed)
        self.favicon_edit.textChanged.connect(self.on_config_changed)


        # Meta y SEO
        self.keywords_edit.textChanged.connect(self.on_config_changed)
        self.author_edit.textChanged.connect(self.on_config_changed)
        self.canonical_edit.textChanged.connect(self.on_config_changed)
        self.robots_index.toggled.connect(self.on_config_changed)
        self.robots_follow.toggled.connect(self.on_config_changed)
        self.robots_noarchive.toggled.connect(self.on_config_changed)
        
        # Open Graph
        self.og_title.textChanged.connect(self.on_config_changed)
        self.og_description.textChanged.connect(self.on_config_changed)
        self.og_image.textChanged.connect(self.on_config_changed)
        self.og_type.currentTextChanged.connect(self.on_config_changed)
        
        # Twitter
        self.twitter_card.currentTextChanged.connect(self.on_config_changed)
        self.twitter_site.textChanged.connect(self.on_config_changed)
        self.twitter_creator.textChanged.connect(self.on_config_changed)
        
        # CDNs
        for checkbox in self.cdn_checkboxes.values():
            checkbox.toggled.connect(self.on_config_changed)
        for url_edit in self.cdn_url_edits.values():
            url_edit.textChanged.connect(self.on_config_changed)
        
        # Scripts
        self.head_scripts.textChanged.connect(self.on_config_changed)
        self.body_scripts.textChanged.connect(self.on_config_changed)
    
    def on_config_changed(self):
        """Handler cuando cambia alguna configuración"""
        # Actualizar datos
        self.update_config_data()
        
        # Emitir signal con los nuevos datos
        self.config_changed.emit(self.config_data)
    
    def update_config_data(self):
        """Actualizar los datos de configuración desde la UI"""
        # Información básica
        self.config_data["general"]["title"] = self.title_edit.text()
        self.config_data["general"]["description"] = self.description_edit.toPlainText()
        self.config_data["general"]["lang"] = self.lang_combo.currentData() or "es"
        self.config_data["general"]["charset"] = self.charset_combo.currentText()
        self.config_data["general"]["favicon"] = self.favicon_edit.text()

        # Meta y SEO
        self.config_data["meta"]["keywords"] = self.keywords_edit.text()
        self.config_data["meta"]["author"] = self.author_edit.text()
        self.config_data["meta"]["canonical_url"] = self.canonical_edit.text()
        
        # Robots
        robots_parts = []
        if self.robots_index.isChecked():
            robots_parts.append("index")
        else:
            robots_parts.append("noindex")
        if self.robots_follow.isChecked():
            robots_parts.append("follow")
        else:
            robots_parts.append("nofollow")
        if self.robots_noarchive.isChecked():
            robots_parts.append("noarchive")
        self.config_data["meta"]["robots"] = ",".join(robots_parts)
        
        # Open Graph
        self.config_data["og"]["title"] = self.og_title.text()
        self.config_data["og"]["description"] = self.og_description.toPlainText()
        self.config_data["og"]["image"] = self.og_image.text()
        self.config_data["og"]["type"] = self.og_type.currentText()
        
        # Twitter
        self.config_data["twitter"]["card"] = self.twitter_card.currentText()
        self.config_data["twitter"]["site"] = self.twitter_site.text()
        self.config_data["twitter"]["creator"] = self.twitter_creator.text()
        
        # CDNs
        for cdn_key in self.config_data["cdns"]:
            if cdn_key in self.cdn_checkboxes:
                self.config_data["cdns"][cdn_key]["enabled"] = self.cdn_checkboxes[cdn_key].isChecked()
                self.config_data["cdns"][cdn_key]["url"] = self.cdn_url_edits[cdn_key].text()
        
        # Scripts
        self.config_data["scripts"]["head"] = self.head_scripts.toPlainText()
        self.config_data["scripts"]["body"] = self.body_scripts.toPlainText()
    
    def get_config_data(self):
        """Obtener los datos de configuración actuales"""
        self.update_config_data()
        return self.config_data
    
    def set_config_data(self, config_data):
        """Establecer datos de configuración"""
        self.config_data = config_data