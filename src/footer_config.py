from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QCheckBox, QTabWidget, QHBoxLayout,
    QTextEdit, QLabel
)
from PySide6.QtCore import Signal


class FooterConfigPanel(QWidget):
    """Panel de configuración del footer"""

    # Signal emitido cuando cambia alguna configuración
    config_changed = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)

        # Datos de configuración del footer
        self.config_data = {
            "enabled": True,
            "contact_social": {
                "address": "",
                "phone": "",
                "email": "",
                "social_media": {
                    "facebook": "",
                    "twitter": "",
                    "instagram": "",
                    "linkedin": "",
                    "youtube": "",
                    "github": ""
                }
            },
            "links": {
                "columns": [
                    {"title": "Columna 1", "links": [{"text": "", "url": ""} for _ in range(3)]},
                    {"title": "Columna 2", "links": [{"text": "", "url": ""} for _ in range(3)]},
                    {"title": "Columna 3", "links": [{"text": "", "url": ""} for _ in range(3)]}
                ]
            },
            "legal": {
                "copyright": "© 2024 Mi Empresa",
                "legal_text": "",
            },
            "newsletter": {
                "enabled": False,
                "placeholder": "Tu email",
                "button_text": "Suscribirse",
            },
            "partners": {
                "logos": ["" for _ in range(5)]
            }
        }

        # Referencias a widgets
        self.contact_inputs = {}
        self.social_inputs = {}
        self.link_title_inputs = []
        self.link_inputs = []
        self.legal_inputs = {}
        self.newsletter_inputs = {}
        self.partner_inputs = []

        self.setup_ui()
        self.connect_signals()

    # -------------------- UI SETUP --------------------
    def setup_ui(self):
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
        self.tabs.addTab(self.create_contact_tab(), "Contacto")
        self.tabs.addTab(self.create_links_tab(), "Enlaces")
        self.tabs.addTab(self.create_legal_tab(), "Legal")
        self.tabs.addTab(self.create_newsletter_tab(), "Newsletter")
        self.tabs.addTab(self.create_partners_tab(), "Partners")

    def create_contact_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Información de contacto
        contact_group = QGroupBox("Información de contacto")
        contact_layout = QFormLayout(contact_group)

        self.contact_inputs["address"] = QLineEdit(self.config_data["contact_social"]["address"])
        contact_layout.addRow("Dirección:", self.contact_inputs["address"])

        self.contact_inputs["phone"] = QLineEdit(self.config_data["contact_social"]["phone"])
        contact_layout.addRow("Teléfono:", self.contact_inputs["phone"])

        self.contact_inputs["email"] = QLineEdit(self.config_data["contact_social"]["email"])
        contact_layout.addRow("Email:", self.contact_inputs["email"])

        layout.addWidget(contact_group)

        # Redes sociales
        social_group = QGroupBox("Redes sociales")
        social_layout = QFormLayout(social_group)

        for network in ["facebook", "twitter", "instagram", "linkedin", "youtube", "github"]:
            self.social_inputs[network] = QLineEdit(self.config_data["contact_social"]["social_media"][network])
            social_layout.addRow(f"{network.capitalize()}:", self.social_inputs[network])

        layout.addWidget(social_group)
        layout.addStretch()
        return tab

    def create_links_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        for idx, column in enumerate(self.config_data["links"]["columns"]):
            group = QGroupBox(f"Columna {idx + 1}")
            group_layout = QFormLayout(group)

            title_input = QLineEdit(column["title"])
            self.link_title_inputs.append(title_input)
            group_layout.addRow("Título columna:", title_input)

            link_inputs_col = []
            for link_idx in range(3):
                text_input = QLineEdit(column["links"][link_idx]["text"])
                url_input = QLineEdit(column["links"][link_idx]["url"])
                pair_layout = QHBoxLayout()
                pair_layout.addWidget(QLabel("Texto:"))
                pair_layout.addWidget(text_input)
                pair_layout.addWidget(QLabel("URL:"))
                pair_layout.addWidget(url_input)
                group_layout.addRow(f"Link {link_idx + 1}", pair_layout)
                link_inputs_col.append((text_input, url_input))
            self.link_inputs.append(link_inputs_col)

            layout.addWidget(group)

        layout.addStretch()
        return tab

    def create_legal_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        self.legal_inputs["copyright"] = QLineEdit(self.config_data["legal"]["copyright"])
        layout.addRow("Copyright:", self.legal_inputs["copyright"])

        self.legal_inputs["legal_text"] = QTextEdit(self.config_data["legal"]["legal_text"])
        self.legal_inputs["legal_text"].setMaximumHeight(80)
        layout.addRow("Texto legal:", self.legal_inputs["legal_text"])

        return tab

    def create_newsletter_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        self.newsletter_inputs["enabled"] = QCheckBox("Habilitar Newsletter")
        self.newsletter_inputs["enabled"].setChecked(self.config_data["newsletter"]["enabled"])
        layout.addRow("", self.newsletter_inputs["enabled"])

        self.newsletter_inputs["placeholder"] = QLineEdit(self.config_data["newsletter"]["placeholder"])
        layout.addRow("Placeholder:", self.newsletter_inputs["placeholder"])

        self.newsletter_inputs["button_text"] = QLineEdit(self.config_data["newsletter"]["button_text"])
        layout.addRow("Texto botón:", self.newsletter_inputs["button_text"])

        return tab

    def create_partners_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)

        for idx in range(len(self.config_data["partners"]["logos"])):
            line_edit = QLineEdit(self.config_data["partners"]["logos"][idx])
            self.partner_inputs.append(line_edit)
            layout.addRow(f"Logo {idx + 1} URL:", line_edit)

        layout.addRow("", QLabel("Dejar vacío para omitir logos"))
        return tab

    # -------------------- SIGNALS --------------------
    def connect_signals(self):
        self.enabled_checkbox.toggled.connect(self.on_enabled_toggled)

        for key, widget in self.contact_inputs.items():
            widget.textChanged.connect(lambda text, k=key: self.update_contact(k, text))
        for key, widget in self.social_inputs.items():
            widget.textChanged.connect(lambda text, k=key: self.update_social(k, text))

        for idx, title_input in enumerate(self.link_title_inputs):
            title_input.textChanged.connect(lambda text, i=idx: self.update_link_title(i, text))
        for col_idx, link_inputs_col in enumerate(self.link_inputs):
            for link_idx, (text_input, url_input) in enumerate(link_inputs_col):
                text_input.textChanged.connect(lambda text, c=col_idx, l=link_idx: self.update_link(c, l, "text", text))
                url_input.textChanged.connect(lambda text, c=col_idx, l=link_idx: self.update_link(c, l, "url", text))

        self.legal_inputs["copyright"].textChanged.connect(
            lambda text: self.update_legal("copyright", text))
        self.legal_inputs["legal_text"].textChanged.connect(
            lambda text: self.update_legal("legal_text", text))

        self.newsletter_inputs["enabled"].toggled.connect(
            lambda checked: self.update_newsletter("enabled", checked))
        self.newsletter_inputs["placeholder"].textChanged.connect(
            lambda text: self.update_newsletter("placeholder", text))
        self.newsletter_inputs["button_text"].textChanged.connect(
            lambda text: self.update_newsletter("button_text", text))

        for idx, widget in enumerate(self.partner_inputs):
            widget.textChanged.connect(lambda text, i=idx: self.update_partner_logo(i, text))

    # -------------------- UPDATE METHODS --------------------
    def on_enabled_toggled(self, checked):
        self.config_data["enabled"] = checked
        self.tabs.setEnabled(checked)
        self.config_changed.emit(self.config_data)

    def update_contact(self, key, value):
        self.config_data["contact_social"][key] = value
        self.config_changed.emit(self.config_data)

    def update_social(self, network, value):
        self.config_data["contact_social"]["social_media"][network] = value
        self.config_changed.emit(self.config_data)

    def update_link_title(self, index, value):
        self.config_data["links"]["columns"][index]["title"] = value
        self.config_changed.emit(self.config_data)

    def update_link(self, col, idx, field, value):
        self.config_data["links"]["columns"][col]["links"][idx][field] = value
        self.config_changed.emit(self.config_data)

    def update_legal(self, key, value):
        self.config_data["legal"][key] = value
        self.config_changed.emit(self.config_data)

    def update_newsletter(self, key, value):
        self.config_data["newsletter"][key] = value
        self.config_changed.emit(self.config_data)

    def update_partner_logo(self, index, value):
        self.config_data["partners"]["logos"][index] = value
        self.config_changed.emit(self.config_data)