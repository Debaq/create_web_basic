from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QCheckBox, QComboBox, QLabel, QTabWidget,
    QDoubleSpinBox, QSpinBox, QGridLayout
)
from PySide6.QtCore import Signal
from ui_tools import ColorPickerWithInput, FontComboBox


class HeaderConfigPanel(QWidget):
    """Panel de configuración del header"""

    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)
    # Signal específico para cambios de color - emite: color_key, color_value
    color_changed = Signal(str, str)

    def __init__(self, active_cdns=None, active_sections=None, parent=None):
        super().__init__(parent)

        # CDNs activos para fuentes
        self.active_cdns = active_cdns or {}

        # Secciones activas para nav links
        self.active_sections = active_sections or []

        # Secciones que NO aparecen en navegación
        self.excluded_sections = {
            "header", "footer", "hero", "sidebar_left", "sidebar_right"
        }

        # Mapeo de colores locales del header a colores globales
        self.color_mapping = {
            "background_color": "header_bg",
            "text_color": "header_text",
            "link_color": "header_link",
            "link_hover_color": "header_link_hover",
            "border_color": "header_border"
        }

        # Datos de configuración del header
        self.config_data = {
            "enabled": False,
            "basic": {
                "brand_title": "Mi Sitio Web",
                "logo_url": "",
                "logo_link": ""
            },
            "style": {
                "background_color": "#ffffff",
                "text_color": "#333333",
                "link_color": "#007bff",
                "link_hover_color": "#0056b3",
                "border_color": "#dee2e6",
                "opacity": 1.0,
                "height_auto": True,
                "height_px": 80,
                "font_family": "system-ui, sans-serif"
            },
            "elements": {
                "nav_links": {},  # Se genera dinámicamente
                "cta_button": {
                    "text": "",
                    "link": "",
                    "style": "primary"
                },
                "contact_info": {
                    "phone": "",
                    "email": ""
                },
                "social_media": {
                    "facebook": "",
                    "twitter": "",
                    "instagram": "",
                    "linkedin": "",
                    "youtube": "",
                    "github": ""
                },
                "language": {
                    "show_selector": False,
                    "available_languages": "es,en,fr"
                }
            },
            "behavior": {
                "animation": {
                    "type": "fadeIn",
                    "duration": 0.5
                },
                "scroll_behavior": {
                    "type": "none",
                    "threshold": 100
                },
                "sticky": False
            }
        }

        # Referencias a widgets dinámicos
        self.nav_checkboxes = {}
        self.nav_text_inputs = {}
        self.nav_group = None

        # Referencias a color pickers
        self.color_pickers = {}

        self.setup_ui()
        self.connect_signals()
        self.update_nav_links()

    def update_sections(self, active_sections):
        """Actualizar secciones activas y regenerar nav links"""
        self.active_sections = active_sections
        self.update_nav_links()
        self.rebuild_nav_group()

    def update_nav_links(self):
        """Actualizar nav_links basado en secciones activas"""
        # Filtrar secciones que deben aparecer en navegación
        nav_sections = []
        for section in self.active_sections:
            section_type = getattr(section, 'section_type', '')
            if section_type not in self.excluded_sections:
                nav_sections.append(section)

        # Crear/actualizar nav_links
        new_nav_links = {}
        for section in nav_sections:
            section_name = getattr(section, 'name', '')
            if section_name:
                # Mantener configuración existente si ya existe
                if section_name in self.config_data["elements"]["nav_links"]:
                    new_nav_links[section_name] = self.config_data["elements"]["nav_links"][section_name]
                else:
                    # Crear nueva entrada
                    new_nav_links[section_name] = {
                        "enabled": True,
                        "text": section_name
                    }

        self.config_data["elements"]["nav_links"] = new_nav_links

    def setup_ui(self):
        """Configurar la interfaz"""
        layout = QVBoxLayout(self)

        # Checkbox principal para activar/desactivar
        self.enabled_checkbox = QCheckBox("Activar Header")
        self.enabled_checkbox.setChecked(self.config_data["enabled"])
        layout.addWidget(self.enabled_checkbox)

        # Tabs de configuración
        self.tabs = QTabWidget()
        self.tabs.setEnabled(self.config_data["enabled"])
        layout.addWidget(self.tabs)

        # Crear tabs
        self.tabs.addTab(self.create_basic_tab(), "Básico")
        self.tabs.addTab(self.create_style_tab(), "Estilo")
        self.tabs.addTab(self.create_elements_tab(), "Elementos")
        self.tabs.addTab(self.create_behavior_tab(), "Comportamiento")

    def create_basic_tab(self):
        """Tab de configuración básica"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Título de marca
        self.brand_title_input = QLineEdit(self.config_data["basic"]["brand_title"])
        layout.addRow("Título marca:", self.brand_title_input)

        # Logo URL
        self.logo_url_input = QLineEdit(self.config_data["basic"]["logo_url"])
        self.logo_url_input.setPlaceholderText("https://ejemplo.com/logo.png")
        layout.addRow("Logo URL:", self.logo_url_input)

        # Logo Link
        self.logo_link_input = QLineEdit(self.config_data["basic"]["logo_link"])
        self.logo_link_input.setPlaceholderText("https://ejemplo.com")
        layout.addRow("Logo Link:", self.logo_link_input)

        return tab

    def create_style_tab(self):
        """Tab de configuración de estilo"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Colores del header usando ColorPickerWithInput
        colors_group = QGroupBox("Colores")
        colors_layout = QFormLayout(colors_group)

        # Color de fondo
        self.bg_color_picker = ColorPickerWithInput(self.config_data["style"]["background_color"])
        self.bg_color_picker.color_changed.connect(lambda color: self.on_header_color_changed("background_color", color))
        self.color_pickers["background_color"] = self.bg_color_picker
        colors_layout.addRow("Fondo:", self.bg_color_picker)

        # Color de texto
        self.text_color_picker = ColorPickerWithInput(self.config_data["style"]["text_color"])
        self.text_color_picker.color_changed.connect(lambda color: self.on_header_color_changed("text_color", color))
        self.color_pickers["text_color"] = self.text_color_picker
        colors_layout.addRow("Texto:", self.text_color_picker)

        # Color de enlaces
        self.link_color_picker = ColorPickerWithInput(self.config_data["style"]["link_color"])
        self.link_color_picker.color_changed.connect(lambda color: self.on_header_color_changed("link_color", color))
        self.color_pickers["link_color"] = self.link_color_picker
        colors_layout.addRow("Enlaces:", self.link_color_picker)

        # Color de enlaces hover
        self.link_hover_color_picker = ColorPickerWithInput(self.config_data["style"]["link_hover_color"])
        self.link_hover_color_picker.color_changed.connect(lambda color: self.on_header_color_changed("link_hover_color", color))
        self.color_pickers["link_hover_color"] = self.link_hover_color_picker
        colors_layout.addRow("Enlaces hover:", self.link_hover_color_picker)

        # Color de borde
        self.border_color_picker = ColorPickerWithInput(self.config_data["style"]["border_color"])
        self.border_color_picker.color_changed.connect(lambda color: self.on_header_color_changed("border_color", color))
        self.color_pickers["border_color"] = self.border_color_picker
        colors_layout.addRow("Borde:", self.border_color_picker)

        layout.addRow("", colors_group)

        # Opacidad
        self.opacity_spin = QDoubleSpinBox()
        self.opacity_spin.setRange(0.0, 1.0)
        self.opacity_spin.setSingleStep(0.1)
        self.opacity_spin.setDecimals(1)
        self.opacity_spin.setValue(self.config_data["style"]["opacity"])
        layout.addRow("Opacidad:", self.opacity_spin)

        # Altura
        height_layout = QHBoxLayout()
        self.height_auto_check = QCheckBox("Auto")
        self.height_auto_check.setChecked(self.config_data["style"]["height_auto"])
        height_layout.addWidget(self.height_auto_check)

        self.height_spin = QSpinBox()
        self.height_spin.setRange(40, 200)
        self.height_spin.setSuffix(" px")
        self.height_spin.setValue(self.config_data["style"]["height_px"])
        self.height_spin.setEnabled(not self.config_data["style"]["height_auto"])
        height_layout.addWidget(self.height_spin)

        layout.addRow("Altura:", height_layout)

        # Fuente del título
        active_fonts = [key for key, data in self.active_cdns.items()
                       if data.get("enabled") and "fonts" in key]
        self.font_combo = FontComboBox(active_fonts)
        self.font_combo.set_font_family(self.config_data["style"]["font_family"])
        layout.addRow("Fuente del título:", self.font_combo)

        return tab

    def create_elements_tab(self):
        """Tab de configuración de elementos"""
        tab = QWidget()
        self.elements_layout = QVBoxLayout(tab)

        # Links de navegación (dinámico)
        self.nav_group = QGroupBox("Links de Navegación")
        self.elements_layout.addWidget(self.nav_group)

        # Botón de llamada a la acción
        cta_group = QGroupBox("Botón de Llamada a la Acción")
        cta_layout = QFormLayout(cta_group)

        self.cta_text_input = QLineEdit(self.config_data["elements"]["cta_button"]["text"])
        self.cta_text_input.setPlaceholderText("Texto del botón")
        cta_layout.addRow("Texto/Icono:", self.cta_text_input)

        self.cta_link_input = QLineEdit(self.config_data["elements"]["cta_button"]["link"])
        self.cta_link_input.setPlaceholderText("https://ejemplo.com")
        cta_layout.addRow("Enlace:", self.cta_link_input)

        self.cta_style_combo = QComboBox()
        self.cta_style_combo.addItems(["primary", "secondary", "success", "danger", "warning", "info"])
        self.cta_style_combo.setCurrentText(self.config_data["elements"]["cta_button"]["style"])
        cta_layout.addRow("Estilo:", self.cta_style_combo)

        self.elements_layout.addWidget(cta_group)

        # Información de contacto
        contact_group = QGroupBox("Información de Contacto")
        contact_layout = QFormLayout(contact_group)

        self.contact_phone_input = QLineEdit(self.config_data["elements"]["contact_info"]["phone"])
        self.contact_phone_input.setPlaceholderText("+56 9 1234 5678")
        contact_layout.addRow("Teléfono:", self.contact_phone_input)

        self.contact_email_input = QLineEdit(self.config_data["elements"]["contact_info"]["email"])
        self.contact_email_input.setPlaceholderText("contacto@ejemplo.com")
        contact_layout.addRow("Email:", self.contact_email_input)

        self.elements_layout.addWidget(contact_group)

        # Redes sociales
        social_group = QGroupBox("Redes Sociales")
        social_layout = QFormLayout(social_group)

        self.social_inputs = {}
        social_platforms = [
            ("facebook", "Facebook"),
            ("twitter", "Twitter/X"),
            ("instagram", "Instagram"),
            ("linkedin", "LinkedIn"),
            ("youtube", "YouTube"),
            ("github", "GitHub")
        ]

        for key, label in social_platforms:
            input_field = QLineEdit(self.config_data["elements"]["social_media"][key])
            input_field.setPlaceholderText(f"https://{key}.com/usuario")
            self.social_inputs[key] = input_field
            social_layout.addRow(f"{label}:", input_field)

        self.elements_layout.addWidget(social_group)

        # Idioma
        language_group = QGroupBox("Idioma")
        language_layout = QFormLayout(language_group)

        self.language_show_check = QCheckBox("Mostrar selector de idioma")
        self.language_show_check.setChecked(self.config_data["elements"]["language"]["show_selector"])
        language_layout.addRow("", self.language_show_check)

        self.language_available_input = QLineEdit(self.config_data["elements"]["language"]["available_languages"])
        self.language_available_input.setPlaceholderText("es,en,fr,de")
        language_layout.addRow("Idiomas disponibles:", self.language_available_input)

        self.elements_layout.addWidget(language_group)
        self.elements_layout.addStretch()

        return tab

    def rebuild_nav_group(self):
        """Reconstruir el grupo de navegación dinámicamente"""
        if not self.nav_group:
            return

        # Limpiar layout existente
        old_layout = self.nav_group.layout()
        if old_layout:
            while old_layout.count():
                child = old_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

        # Crear nuevo layout
        nav_layout = QGridLayout(self.nav_group)

        # Limpiar referencias anteriores
        self.nav_checkboxes.clear()
        self.nav_text_inputs.clear()

        # Si no hay nav_links, mostrar mensaje
        if not self.config_data["elements"]["nav_links"]:
            no_sections_label = QLabel("No hay secciones disponibles para navegación")
            no_sections_label.setStyleSheet("color: #666; font-style: italic;")
            nav_layout.addWidget(no_sections_label, 0, 0, 1, 3)
            return

        # Crear controles para cada nav_link
        row = 0
        for link_key, link_data in self.config_data["elements"]["nav_links"].items():
            # Checkbox para activar/desactivar
            checkbox = QCheckBox()
            checkbox.setChecked(link_data["enabled"])
            checkbox.toggled.connect(self.on_config_changed)
            self.nav_checkboxes[link_key] = checkbox
            nav_layout.addWidget(checkbox, row, 0)

            # Label con el nombre del link
            label = QLabel(link_key)
            label.setMinimumWidth(120)
            nav_layout.addWidget(label, row, 1)

            # Input para el texto
            text_input = QLineEdit(link_data["text"])
            text_input.textChanged.connect(self.on_config_changed)
            self.nav_text_inputs[link_key] = text_input
            nav_layout.addWidget(text_input, row, 2)

            row += 1

    def create_behavior_tab(self):
        """Tab de configuración de comportamiento"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Animaciones
        animation_group = QGroupBox("Animaciones")
        animation_layout = QFormLayout(animation_group)

        self.animation_type_combo = QComboBox()
        self.animation_type_combo.addItems([
            "none", "fadeIn", "slideDown", "slideUp", "slideLeft", "slideRight", "zoomIn"
        ])
        self.animation_type_combo.setCurrentText(self.config_data["behavior"]["animation"]["type"])
        animation_layout.addRow("Tipo de animación:", self.animation_type_combo)

        self.animation_duration_spin = QDoubleSpinBox()
        self.animation_duration_spin.setRange(0.1, 3.0)
        self.animation_duration_spin.setSingleStep(0.1)
        self.animation_duration_spin.setDecimals(1)
        self.animation_duration_spin.setSuffix(" s")
        self.animation_duration_spin.setValue(self.config_data["behavior"]["animation"]["duration"])
        animation_layout.addRow("Duración:", self.animation_duration_spin)

        layout.addWidget(animation_group)

        # Comportamiento en scroll
        scroll_group = QGroupBox("Comportamiento en Scroll")
        scroll_layout = QFormLayout(scroll_group)

        self.scroll_behavior_combo = QComboBox()
        self.scroll_behavior_combo.addItems([
            "none", "hide", "shrink", "change_color", "add_shadow"
        ])
        self.scroll_behavior_combo.setCurrentText(self.config_data["behavior"]["scroll_behavior"]["type"])
        scroll_layout.addRow("Comportamiento:", self.scroll_behavior_combo)

        self.scroll_threshold_spin = QSpinBox()
        self.scroll_threshold_spin.setRange(10, 500)
        self.scroll_threshold_spin.setSuffix(" px")
        self.scroll_threshold_spin.setValue(self.config_data["behavior"]["scroll_behavior"]["threshold"])
        scroll_layout.addRow("Umbral de scroll:", self.scroll_threshold_spin)

        layout.addWidget(scroll_group)

        # Header pegajoso
        self.sticky_check = QCheckBox("Header pegajoso (sticky)")
        self.sticky_check.setChecked(self.config_data["behavior"]["sticky"])
        layout.addWidget(self.sticky_check)

        layout.addStretch()

        return tab

    def connect_signals(self):
        """Conectar signals de cambios"""
        # Checkbox principal
        self.enabled_checkbox.toggled.connect(self.on_enabled_changed)

        # Tab básico
        self.brand_title_input.textChanged.connect(self.on_config_changed)
        self.logo_url_input.textChanged.connect(self.on_config_changed)
        self.logo_link_input.textChanged.connect(self.on_config_changed)

        # Tab estilo (colores ya están conectados en create_style_tab)
        self.opacity_spin.valueChanged.connect(self.on_config_changed)
        self.height_auto_check.toggled.connect(self.on_height_auto_changed)
        self.height_spin.valueChanged.connect(self.on_config_changed)
        self.font_combo.currentTextChanged.connect(self.on_config_changed)

        # Tab elementos (CTA, contacto, redes sociales, idioma)
        self.cta_text_input.textChanged.connect(self.on_config_changed)
        self.cta_link_input.textChanged.connect(self.on_config_changed)
        self.cta_style_combo.currentTextChanged.connect(self.on_config_changed)

        self.contact_phone_input.textChanged.connect(self.on_config_changed)
        self.contact_email_input.textChanged.connect(self.on_config_changed)

        for social_input in self.social_inputs.values():
            social_input.textChanged.connect(self.on_config_changed)

        self.language_show_check.toggled.connect(self.on_config_changed)
        self.language_available_input.textChanged.connect(self.on_config_changed)

        # Tab comportamiento
        self.animation_type_combo.currentTextChanged.connect(self.on_config_changed)
        self.animation_duration_spin.valueChanged.connect(self.on_config_changed)
        self.scroll_behavior_combo.currentTextChanged.connect(self.on_config_changed)
        self.scroll_threshold_spin.valueChanged.connect(self.on_config_changed)
        self.sticky_check.toggled.connect(self.on_config_changed)

    def on_enabled_changed(self, enabled):
        """Handler cuando se activa/desactiva el header"""
        self.config_data["enabled"] = enabled
        self.tabs.setEnabled(enabled)
        self.on_config_changed()

    def on_height_auto_changed(self, auto):
        """Handler cuando cambia altura automática"""
        self.height_spin.setEnabled(not auto)
        self.on_config_changed()

    def on_header_color_changed(self, local_color_key, new_color):
        """Handler cuando cambia un color específico del header"""
        # Actualizar config local
        self.config_data["style"][local_color_key] = new_color

        # Obtener la clave global correspondiente
        if local_color_key in self.color_mapping:
            global_color_key = self.color_mapping[local_color_key]
            # Emitir signal para sincronizar con general_config
            self.color_changed.emit(global_color_key, new_color)

        # Emitir cambio de configuración
        self.on_config_changed()

    def initialize_colors_from_general(self, general_colors):
        """Inicializar colores del header desde general_config al inicio"""
        for local_key, global_key in self.color_mapping.items():
            if global_key in general_colors:
                color_value = general_colors[global_key]
                self.config_data["style"][local_key] = color_value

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
            self.config_data["style"][local_color_key] = new_color

            # Actualizar UI sin emitir signals (evitar bucle)
            picker = self.color_pickers[local_color_key]
            picker.color_changed.disconnect()
            picker.set_color(new_color)
            # Reconectar con el handler correcto
            picker.color_changed.connect(lambda color, key=local_color_key: self.on_header_color_changed(key, color))

            # Solo emitir config_changed, no color_changed para evitar bucle
            self.config_changed.emit(self.config_data)

    def on_config_changed(self):
        """Handler cuando cambia alguna configuración"""
        self.update_config_data()
        self.config_changed.emit(self.config_data)

    def update_config_data(self):
        """Actualizar los datos de configuración desde la UI"""
        # Básico
        self.config_data["basic"]["brand_title"] = self.brand_title_input.text()
        self.config_data["basic"]["logo_url"] = self.logo_url_input.text()
        self.config_data["basic"]["logo_link"] = self.logo_link_input.text()

        # Estilo (colores ya se actualizan en on_header_color_changed)
        self.config_data["style"]["opacity"] = self.opacity_spin.value()
        self.config_data["style"]["height_auto"] = self.height_auto_check.isChecked()
        self.config_data["style"]["height_px"] = self.height_spin.value()
        self.config_data["style"]["font_family"] = self.font_combo.get_font_family()

        # Elementos - Nav links (dinámicos)
        for link_key in self.config_data["elements"]["nav_links"]:
            if link_key in self.nav_checkboxes and link_key in self.nav_text_inputs:
                self.config_data["elements"]["nav_links"][link_key]["enabled"] = self.nav_checkboxes[link_key].isChecked()
                self.config_data["elements"]["nav_links"][link_key]["text"] = self.nav_text_inputs[link_key].text()

        # Elementos - CTA
        self.config_data["elements"]["cta_button"]["text"] = self.cta_text_input.text()
        self.config_data["elements"]["cta_button"]["link"] = self.cta_link_input.text()
        self.config_data["elements"]["cta_button"]["style"] = self.cta_style_combo.currentText()

        # Elementos - Contacto
        self.config_data["elements"]["contact_info"]["phone"] = self.contact_phone_input.text()
        self.config_data["elements"]["contact_info"]["email"] = self.contact_email_input.text()

        # Elementos - Redes sociales
        for key, input_field in self.social_inputs.items():
            self.config_data["elements"]["social_media"][key] = input_field.text()

        # Elementos - Idioma
        self.config_data["elements"]["language"]["show_selector"] = self.language_show_check.isChecked()
        self.config_data["elements"]["language"]["available_languages"] = self.language_available_input.text()

        # Comportamiento
        self.config_data["behavior"]["animation"]["type"] = self.animation_type_combo.currentText()
        self.config_data["behavior"]["animation"]["duration"] = self.animation_duration_spin.value()
        self.config_data["behavior"]["scroll_behavior"]["type"] = self.scroll_behavior_combo.currentText()
        self.config_data["behavior"]["scroll_behavior"]["threshold"] = self.scroll_threshold_spin.value()
        self.config_data["behavior"]["sticky"] = self.sticky_check.isChecked()

    def get_config_data(self):
        """Obtener los datos de configuración actuales"""
        self.update_config_data()
        return self.config_data

    def set_config_data(self, config_data):
        """Establecer datos de configuración"""
        self.config_data = config_data
        # Aquí podrías actualizar la UI si es necesario

    def update_active_cdns(self, active_cdns):
        """Actualizar CDNs activos y regenerar combo de fuentes"""
        self.active_cdns = active_cdns
        if hasattr(self, 'font_combo'):
            active_fonts = [key for key, data in active_cdns.items()
                           if data.get("enabled") and "fonts" in key]
            self.font_combo.update_active_fonts(active_fonts)
