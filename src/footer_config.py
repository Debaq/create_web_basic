from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QCheckBox, QComboBox, QLabel, QTabWidget,
    QTextEdit, QGridLayout
)
from PySide6.QtCore import Signal
from ui_tools import ColorPickerWithInput, FontComboBox
from icon_inputs import IconLineEdit, IconTextEdit


class FooterConfigPanel(QWidget):
    """Panel de configuración del footer"""

    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)
    # Signal específico para cambios de color - emite: color_key, color_value
    color_changed = Signal(str, str)

    def __init__(self, active_cdns=None, parent=None):
        super().__init__(parent)

        # CDNs activos para fuentes e iconos
        self.active_cdns = active_cdns or {}

        # Mapeo de colores locales del footer a colores globales
        self.color_mapping = {
            "background_color": "footer_bg",
            "text_color": "footer_text",
            "link_color": "footer_link",
            "link_hover_color": "footer_link_hover",
            "border_color": "footer_border"
        }

        # Datos de configuración del footer
        self.config_data = {
            "enabled": True,
            "basic": {
                "layout": "4_columns",  # "1_column", "2_columns", "3_columns", "4_columns"
                "background_color": "#212529",
                "text_color": "#ffffff",
                "link_color": "#ffffff",
                "link_hover_color": "#007bff",
                "border_top": True,
                "border_color": "#dee2e6"
            },
            "company": {
                "logo_url": "",
                "company_name": "Mi Empresa",
                "description": "Descripción breve de la empresa y sus servicios.",
                "address": "",
                "phone": "",
                "email": ""
            },
            "links": {
                "column_1": {
                    "title": "Servicios",
                    "links": [
                        {"text": "Servicio 1", "url": "#"},
                        {"text": "Servicio 2", "url": "#"},
                        {"text": "Servicio 3", "url": "#"}
                    ]
                },
                "column_2": {
                    "title": "Empresa",
                    "links": [
                        {"text": "Sobre nosotros", "url": "#"},
                        {"text": "Equipo", "url": "#"},
                        {"text": "Carreras", "url": "#"}
                    ]
                },
                "column_3": {
                    "title": "Soporte",
                    "links": [
                        {"text": "Ayuda", "url": "#"},
                        {"text": "Contacto", "url": "#"},
                        {"text": "FAQ", "url": "#"}
                    ]
                }
            },
            "social": {
                "title": "Síguenos",
                "facebook": "",
                "twitter": "",
                "instagram": "",
                "linkedin": "",
                "youtube": "",
                "github": ""
            },
            "newsletter": {
                "enabled": False,
                "title": "Newsletter",
                "description": "Suscríbete para recibir noticias y actualizaciones.",
                "button_text": "Suscribirse",
                "placeholder": "Tu email"
            },
            "legal": {
                "copyright_text": "© 2025 Mi Empresa. Todos los derechos reservados.",
                "privacy_policy_url": "",
                "terms_url": "",
                "cookies_url": ""
            }
        }

        # Referencias a widgets de enlaces dinámicos
        self.link_inputs = {}

        # Referencias a color pickers
        self.color_pickers = {}

        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        """Configurar la interfaz"""
        layout = QVBoxLayout(self)

        # Checkbox principal para activar/desactivar
        self.enabled_checkbox = QCheckBox("Activar Footer")
        self.enabled_checkbox.setChecked(self.config_data["enabled"])
        layout.addWidget(self.enabled_checkbox)

        # Tabs de configuración
        self.tabs = QTabWidget()
        self.tabs.setEnabled(self.config_data["enabled"])
        layout.addWidget(self.tabs)

        # Crear tabs
        self.tabs.addTab(self.create_basic_tab(), "Básico")
        self.tabs.addTab(self.create_company_tab(), "Empresa")
        self.tabs.addTab(self.create_links_tab(), "Enlaces")
        self.tabs.addTab(self.create_social_tab(), "Redes Sociales")
        self.tabs.addTab(self.create_newsletter_tab(), "Newsletter")
        self.tabs.addTab(self.create_legal_tab(), "Legal")

    def create_basic_tab(self):
        """Tab de configuración básica"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Layout del footer
        layout_group = QGroupBox("Diseño")
        layout_form = QFormLayout(layout_group)

        self.layout_combo = QComboBox()
        self.layout_combo.addItem("1 Columna", "1_column")
        self.layout_combo.addItem("2 Columnas", "2_columns")
        self.layout_combo.addItem("3 Columnas", "3_columns")
        self.layout_combo.addItem("4 Columnas", "4_columns")

        # Seleccionar valor actual
        for i in range(self.layout_combo.count()):
            if self.layout_combo.itemData(i) == self.config_data["basic"]["layout"]:
                self.layout_combo.setCurrentIndex(i)
                break

        layout_form.addRow("Layout:", self.layout_combo)
        layout.addWidget(layout_group)

        # Colores
        colors_group = QGroupBox("Colores")
        colors_form = QFormLayout(colors_group)

        self.bg_color_picker = ColorPickerWithInput(self.config_data["basic"]["background_color"])
        self.bg_color_picker.color_changed.connect(lambda color: self.on_footer_color_changed("background_color", color))
        self.color_pickers["background_color"] = self.bg_color_picker
        colors_form.addRow("Fondo:", self.bg_color_picker)

        self.text_color_picker = ColorPickerWithInput(self.config_data["basic"]["text_color"])
        self.text_color_picker.color_changed.connect(lambda color: self.on_footer_color_changed("text_color", color))
        self.color_pickers["text_color"] = self.text_color_picker
        colors_form.addRow("Texto:", self.text_color_picker)

        self.link_color_picker = ColorPickerWithInput(self.config_data["basic"]["link_color"])
        self.link_color_picker.color_changed.connect(lambda color: self.on_footer_color_changed("link_color", color))
        self.color_pickers["link_color"] = self.link_color_picker
        colors_form.addRow("Enlaces:", self.link_color_picker)

        self.link_hover_color_picker = ColorPickerWithInput(self.config_data["basic"]["link_hover_color"])
        self.link_hover_color_picker.color_changed.connect(lambda color: self.on_footer_color_changed("link_hover_color", color))
        self.color_pickers["link_hover_color"] = self.link_hover_color_picker
        colors_form.addRow("Enlaces hover:", self.link_hover_color_picker)

        layout.addWidget(colors_group)

        # Borde superior
        border_group = QGroupBox("Borde Superior")
        border_form = QFormLayout(border_group)

        self.border_checkbox = QCheckBox("Mostrar borde superior")
        self.border_checkbox.setChecked(self.config_data["basic"]["border_top"])
        border_form.addRow("", self.border_checkbox)

        self.border_color_picker = ColorPickerWithInput(self.config_data["basic"]["border_color"])
        self.border_color_picker.color_changed.connect(lambda color: self.on_footer_color_changed("border_color", color))
        self.color_pickers["border_color"] = self.border_color_picker
        border_form.addRow("Color del borde:", self.border_color_picker)

        layout.addWidget(border_group)
        layout.addStretch()

        return tab

    def create_company_tab(self):
        """Tab de información de la empresa"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Logo
        self.logo_url_input = IconLineEdit(self.config_data["company"]["logo_url"], self.active_cdns)
        self.logo_url_input.setPlaceholderText("https://ejemplo.com/logo.png")
        layout.addRow("Logo URL:", self.logo_url_input)

        # Nombre de la empresa
        self.company_name_input = IconLineEdit(self.config_data["company"]["company_name"], self.active_cdns)
        self.company_name_input.setPlaceholderText("Nombre de la empresa")
        layout.addRow("Nombre:", self.company_name_input)

        # Descripción
        self.description_input = IconTextEdit(self.config_data["company"]["description"], self.active_cdns)
        self.description_input.setPlaceholderText("Descripción breve de la empresa")
        self.description_input.setMaximumHeight(80)
        layout.addRow("Descripción:", self.description_input)

        # Dirección
        self.address_input = IconLineEdit(self.config_data["company"]["address"], self.active_cdns)
        self.address_input.setPlaceholderText("📍 Dirección completa")
        layout.addRow("Dirección:", self.address_input)

        # Teléfono
        self.phone_input = IconLineEdit(self.config_data["company"]["phone"], self.active_cdns)
        self.phone_input.setPlaceholderText("📞 +56 9 1234 5678")
        layout.addRow("Teléfono:", self.phone_input)

        # Email
        self.email_input = IconLineEdit(self.config_data["company"]["email"], self.active_cdns)
        self.email_input.setPlaceholderText("✉️ contacto@empresa.com")
        layout.addRow("Email:", self.email_input)

        return tab

    def create_links_tab(self):
        """Tab de configuración de enlaces"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Crear grupos para cada columna
        for i in range(1, 4):  # Columnas 1, 2, 3
            column_key = f"column_{i}"
            column_data = self.config_data["links"][column_key]

            group = QGroupBox(f"Columna {i}")
            group_layout = QVBoxLayout(group)

            # Título de la columna
            title_input = IconLineEdit(column_data["title"], self.active_cdns)
            title_input.setPlaceholderText(f"Título columna {i}")
            group_layout.addWidget(QLabel("Título:"))
            group_layout.addWidget(title_input)

            # Enlaces de la columna
            links_grid = QGridLayout()
            links_grid.addWidget(QLabel("Texto"), 0, 0)
            links_grid.addWidget(QLabel("URL"), 0, 1)

            # Crear inputs para los enlaces
            column_inputs = {"title": title_input, "links": []}

            for j, link_data in enumerate(column_data["links"]):
                row = j + 1

                text_input = IconLineEdit(link_data["text"], self.active_cdns)
                text_input.setPlaceholderText(f"Enlace {j+1}")
                links_grid.addWidget(text_input, row, 0)

                url_input = IconLineEdit(link_data["url"], self.active_cdns)
                url_input.setPlaceholderText("https://ejemplo.com")
                links_grid.addWidget(url_input, row, 1)

                column_inputs["links"].append({"text": text_input, "url": url_input})

            group_layout.addLayout(links_grid)
            self.link_inputs[column_key] = column_inputs

            layout.addWidget(group)

        layout.addStretch()
        return tab

    def create_social_tab(self):
        """Tab de redes sociales"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Título de la sección
        self.social_title_input = IconLineEdit(self.config_data["social"]["title"], self.active_cdns)
        self.social_title_input.setPlaceholderText("Título de redes sociales")
        layout.addRow("Título:", self.social_title_input)

        # Redes sociales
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
            input_field = IconLineEdit(self.config_data["social"][key], self.active_cdns)
            input_field.setPlaceholderText(f"https://{key}.com/usuario")
            self.social_inputs[key] = input_field
            layout.addRow(f"{label}:", input_field)

        return tab

    def create_newsletter_tab(self):
        """Tab de newsletter"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Activar newsletter
        self.newsletter_enabled_checkbox = QCheckBox("Activar sección de newsletter")
        self.newsletter_enabled_checkbox.setChecked(self.config_data["newsletter"]["enabled"])
        layout.addRow("", self.newsletter_enabled_checkbox)

        # Título
        self.newsletter_title_input = IconLineEdit(self.config_data["newsletter"]["title"], self.active_cdns)
        self.newsletter_title_input.setPlaceholderText("Título del newsletter")
        layout.addRow("Título:", self.newsletter_title_input)

        # Descripción
        self.newsletter_description_input = IconTextEdit(self.config_data["newsletter"]["description"], self.active_cdns)
        self.newsletter_description_input.setPlaceholderText("Descripción del newsletter")
        self.newsletter_description_input.setMaximumHeight(60)
        layout.addRow("Descripción:", self.newsletter_description_input)

        # Texto del botón
        self.newsletter_button_input = IconLineEdit(self.config_data["newsletter"]["button_text"], self.active_cdns)
        self.newsletter_button_input.setPlaceholderText("Texto del botón")
        layout.addRow("Botón:", self.newsletter_button_input)

        # Placeholder del input
        self.newsletter_placeholder_input = IconLineEdit(self.config_data["newsletter"]["placeholder"], self.active_cdns)
        self.newsletter_placeholder_input.setPlaceholderText("Placeholder del campo email")
        layout.addRow("Placeholder:", self.newsletter_placeholder_input)

        return tab

    def create_legal_tab(self):
        """Tab de información legal"""
        tab = QWidget()
        layout = QFormLayout(tab)

        # Copyright
        self.copyright_input = IconLineEdit(self.config_data["legal"]["copyright_text"], self.active_cdns)
        self.copyright_input.setPlaceholderText("© 2025 Mi Empresa. Todos los derechos reservados.")
        layout.addRow("Copyright:", self.copyright_input)

        # Enlaces legales
        self.privacy_url_input = IconLineEdit(self.config_data["legal"]["privacy_policy_url"], self.active_cdns)
        self.privacy_url_input.setPlaceholderText("https://ejemplo.com/privacidad")
        layout.addRow("Política de privacidad:", self.privacy_url_input)

        self.terms_url_input = IconLineEdit(self.config_data["legal"]["terms_url"], self.active_cdns)
        self.terms_url_input.setPlaceholderText("https://ejemplo.com/terminos")
        layout.addRow("Términos de uso:", self.terms_url_input)

        self.cookies_url_input = IconLineEdit(self.config_data["legal"]["cookies_url"], self.active_cdns)
        self.cookies_url_input.setPlaceholderText("https://ejemplo.com/cookies")
        layout.addRow("Política de cookies:", self.cookies_url_input)

        return tab

    def connect_signals(self):
        """Conectar signals de cambios"""
        # Checkbox principal
        self.enabled_checkbox.toggled.connect(self.on_enabled_changed)

        # Tab básico
        self.layout_combo.currentTextChanged.connect(self.on_config_changed)
        # Los color_changed ya están conectados en create_basic_tab
        self.border_checkbox.toggled.connect(self.on_config_changed)

        # Tab empresa
        self.logo_url_input.textChanged.connect(self.on_config_changed)
        self.company_name_input.textChanged.connect(self.on_config_changed)
        self.description_input.textChanged.connect(self.on_config_changed)
        self.address_input.textChanged.connect(self.on_config_changed)
        self.phone_input.textChanged.connect(self.on_config_changed)
        self.email_input.textChanged.connect(self.on_config_changed)

        # Tab enlaces
        for column_inputs in self.link_inputs.values():
            column_inputs["title"].textChanged.connect(self.on_config_changed)
            for link_input in column_inputs["links"]:
                link_input["text"].textChanged.connect(self.on_config_changed)
                link_input["url"].textChanged.connect(self.on_config_changed)

        # Tab redes sociales
        self.social_title_input.textChanged.connect(self.on_config_changed)
        for social_input in self.social_inputs.values():
            social_input.textChanged.connect(self.on_config_changed)

        # Tab newsletter
        self.newsletter_enabled_checkbox.toggled.connect(self.on_config_changed)
        self.newsletter_title_input.textChanged.connect(self.on_config_changed)
        self.newsletter_description_input.textChanged.connect(self.on_config_changed)
        self.newsletter_button_input.textChanged.connect(self.on_config_changed)
        self.newsletter_placeholder_input.textChanged.connect(self.on_config_changed)

        # Tab legal
        self.copyright_input.textChanged.connect(self.on_config_changed)
        self.privacy_url_input.textChanged.connect(self.on_config_changed)
        self.terms_url_input.textChanged.connect(self.on_config_changed)
        self.cookies_url_input.textChanged.connect(self.on_config_changed)

    def on_footer_color_changed(self, local_color_key, new_color):
        """Handler cuando cambia un color específico del footer"""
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
        """Inicializar colores del footer desde general_config al inicio"""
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
            picker.color_changed.connect(lambda color, key=local_color_key: self.on_footer_color_changed(key, color))

            # Solo emitir config_changed, no color_changed para evitar bucle
            self.config_changed.emit(self.config_data)

    def on_enabled_changed(self, enabled):
        """Handler cuando se activa/desactiva el footer"""
        self.config_data["enabled"] = enabled
        self.tabs.setEnabled(enabled)
        self.on_config_changed()

    def on_config_changed(self):
        """Handler cuando cambia alguna configuración"""
        self.update_config_data()
        self.config_changed.emit(self.config_data)

    def update_config_data(self):
        """Actualizar los datos de configuración desde la UI"""
        # Básico
        self.config_data["basic"]["layout"] = self.layout_combo.currentData() or "4_columns"
        # Los colores ya se actualizan en on_footer_color_changed
        self.config_data["basic"]["border_top"] = self.border_checkbox.isChecked()

        # Empresa
        self.config_data["company"]["logo_url"] = self.logo_url_input.text()
        self.config_data["company"]["company_name"] = self.company_name_input.text()
        self.config_data["company"]["description"] = self.description_input.toPlainText()
        self.config_data["company"]["address"] = self.address_input.text()
        self.config_data["company"]["phone"] = self.phone_input.text()
        self.config_data["company"]["email"] = self.email_input.text()

        # Enlaces
        for column_key, column_inputs in self.link_inputs.items():
            self.config_data["links"][column_key]["title"] = column_inputs["title"].text()
            for i, link_input in enumerate(column_inputs["links"]):
                if i < len(self.config_data["links"][column_key]["links"]):
                    self.config_data["links"][column_key]["links"][i]["text"] = link_input["text"].text()
                    self.config_data["links"][column_key]["links"][i]["url"] = link_input["url"].text()

        # Redes sociales
        self.config_data["social"]["title"] = self.social_title_input.text()
        for key, input_field in self.social_inputs.items():
            self.config_data["social"][key] = input_field.text()

        # Newsletter
        self.config_data["newsletter"]["enabled"] = self.newsletter_enabled_checkbox.isChecked()
        self.config_data["newsletter"]["title"] = self.newsletter_title_input.text()
        self.config_data["newsletter"]["description"] = self.newsletter_description_input.toPlainText()
        self.config_data["newsletter"]["button_text"] = self.newsletter_button_input.text()
        self.config_data["newsletter"]["placeholder"] = self.newsletter_placeholder_input.text()

        # Legal
        self.config_data["legal"]["copyright_text"] = self.copyright_input.text()
        self.config_data["legal"]["privacy_policy_url"] = self.privacy_url_input.text()
        self.config_data["legal"]["terms_url"] = self.terms_url_input.text()
        self.config_data["legal"]["cookies_url"] = self.cookies_url_input.text()

    def get_config_data(self):
        """Obtener los datos de configuración actuales"""
        self.update_config_data()
        return self.config_data

    def set_config_data(self, config_data):
        """Establecer datos de configuración"""
        self.config_data = config_data
        # Aquí podrías actualizar la UI si es necesario

    def update_active_cdns(self, active_cdns):
        """Actualizar CDNs activos"""
        self.active_cdns = active_cdns

        # Actualizar IconLineEdit e IconTextEdit
        icon_inputs = [
            'logo_url_input', 'company_name_input', 'description_input',
            'address_input', 'phone_input', 'email_input', 'social_title_input',
            'newsletter_title_input', 'newsletter_description_input',
            'newsletter_button_input', 'newsletter_placeholder_input',
            'copyright_input', 'privacy_url_input', 'terms_url_input', 'cookies_url_input'
        ]

        for input_name in icon_inputs:
            if hasattr(self, input_name):
                getattr(self, input_name).update_active_cdns(active_cdns)

        # Actualizar inputs de redes sociales
        for social_input in self.social_inputs.values():
            social_input.update_active_cdns(active_cdns)

        # Actualizar inputs de enlaces
        for column_inputs in self.link_inputs.values():
            column_inputs["title"].update_active_cdns(active_cdns)
            for link_input in column_inputs["links"]:
                link_input["text"].update_active_cdns(active_cdns)
                link_input["url"].update_active_cdns(active_cdns)
