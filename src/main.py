import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QScrollArea, QGroupBox, QTabWidget
)
from PySide6.QtCore import Qt

# Importar módulos
from viewer_html import HTMLPreviewPanel
from general_config import GeneralConfigPanel
from sections_manager import SectionsManager
from cards_config import CardsConfigPanel
from html_generator import HTMLGenerator
from html_formatter import HTMLFormatter


class HTMLEditor(QMainWindow):
    """Editor HTML simple y funcional"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Editor HTML - Sistema Funcional")
        self.setGeometry(100, 100, 1400, 800)

        self.site_data = {
            "general": {
                "title": "Mi Sitio Web",
                "description": "Descripción del sitio web"
            },
            "sections": []
        }

        self.html_viewer = None
        self.general_config = None
        self.sections_manager = None

        self.setup_ui()
        self.connect_signals()
        self.initialize_colors()
        self.update_preview()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        # Panel editor
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(560)
        scroll.setMaximumWidth(680)
        splitter.addWidget(scroll)

        editor_widget = QWidget()
        scroll.setWidget(editor_widget)
        layout = QVBoxLayout(editor_widget)

        # Tabs principales de configuración
        self.config_tabs = QTabWidget()

        # Tab de configuración general
        self.general_config = GeneralConfigPanel()
        self.config_tabs.addTab(self.general_config, "General")

        # Tab de secciones
        self.sections_manager = SectionsManager(main_editor=self)
        self.sections_manager.set_tabs_widget(self.config_tabs)
        self.config_tabs.addTab(self.sections_manager, "Secciones")

        layout.addWidget(self.config_tabs)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)

        # Panel preview
        self.html_viewer = HTMLPreviewPanel()
        splitter.addWidget(self.html_viewer)

        splitter.setSizes([580, 820])



    def connect_signals(self):
        """Conectar signals entre componentes"""
        if self.html_viewer:
            self.html_viewer.save_requested.connect(self.save_project)
            self.html_viewer.reload_requested.connect(self.reload_preview)
            self.html_viewer.open_browser_requested.connect(self.open_in_browser)

        if self.general_config:
            # Signal general de configuración
            self.general_config.config_changed.connect(self.on_config_changed)
            # Signal específico de colores
            self.general_config.color_changed.connect(self.on_general_color_changed)

        # Signals del gestor de secciones
        if self.sections_manager:
            self.sections_manager.section_created.connect(self.on_section_created)
            self.sections_manager.section_deleted.connect(self.on_section_deleted)
            self.sections_manager.sections_reordered.connect(self.on_sections_reordered)

    def initialize_colors(self):
        """Inicializar colores en todas las secciones desde general_config"""
        if not self.general_config:
            return

        # Obtener colores desde general_config
        general_colors = self.general_config.config_data.get("colors", {})

        # Inicializar colores en secciones existentes
        self.distribute_colors_to_existing_sections(general_colors)

    def distribute_colors_to_existing_sections(self, general_colors):
        """Distribuir colores a secciones ya existentes"""
        if not self.sections_manager:
            return

        for section_name, tab_info in self.sections_manager.dynamic_tabs.items():
            widget = tab_info["widget"]

            # Para header_config específicamente
            if hasattr(widget, 'initialize_colors_from_general'):
                widget.initialize_colors_from_general(general_colors)
                # También conectar signals bidireccionales
                widget.color_changed.connect(self.on_section_color_changed)

    def on_general_color_changed(self, color_key, new_color):
        """Handler cuando cambia un color en general_config"""
        print(f"🎨 Color global cambiado: {color_key} = {new_color}")

        # Distribuir a todas las secciones activas
        if self.sections_manager:
            for section_name, tab_info in self.sections_manager.dynamic_tabs.items():
                widget = tab_info["widget"]

                # Enviar a secciones que pueden recibir colores
                if hasattr(widget, 'receive_color_from_general'):
                    widget.receive_color_from_general(color_key, new_color)

    def on_section_color_changed(self, color_key, new_color):
        """Handler cuando cambia un color en una sección específica"""
        print(f"🏠 Color de sección cambiado: {color_key} = {new_color}")

        # Enviar de vuelta a general_config
        if self.general_config:
            self.general_config.update_color_from_section(color_key, new_color)

    def connect_section_color_signals(self, section_widget):
        """Conectar signals de color de una nueva sección"""
        if hasattr(section_widget, 'color_changed'):
            section_widget.color_changed.connect(self.on_section_color_changed)

        # Inicializar colores de la nueva sección
        if hasattr(section_widget, 'initialize_colors_from_general') and self.general_config:
            general_colors = self.general_config.config_data.get("colors", {})
            section_widget.initialize_colors_from_general(general_colors)

    def save_project(self):
        print("💾 Guardar proyecto")

    def reload_preview(self):
        self.update_preview()

    def open_in_browser(self, html_file_path):
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl.fromLocalFile(html_file_path))

    def on_config_changed(self, config_data):
        self.update_preview()

    def update_preview(self):
        try:
            general_config = self.general_config.get_config_data()
            sections_data = self.sections_manager.get_sections_data()
            active_cdns = general_config.get("cdns", {})

            generator = HTMLGenerator()
            html_content = generator.generate_html(general_config, sections_data, active_cdns)

            # Formatear y validar antes de enviar al visor
            formatter = HTMLFormatter()
            formatted_html, errors = formatter.format_and_validate(html_content)

            # Debug: mostrar errores en consola por ahora
            if errors:
                print(f"🔍 Encontrados {len(errors)} errores/warnings:")
                for error in errors:
                    print(f"  [{error.type.upper()}] Línea {error.line}: {error.message}")
            else:
                print("✅ HTML válido, sin errores")

            if self.html_viewer:
                self.html_viewer.update_preview(formatted_html)

        except Exception as e:
            error_html = f"""
            <html>
            <body>
                <h1 style="color: red;">Error</h1>
                <pre>{str(e)}</pre>
            </body>
            </html>
            """
            if self.html_viewer:
                self.html_viewer.update_preview(error_html)

    def on_section_created(self, name, section_type):
        """Handler cuando se crea una nueva sección"""
        print(f"📄 Sección creada: {name} ({section_type})")

        # Conectar signals de color para la nueva sección
        if self.sections_manager and name in self.sections_manager.dynamic_tabs:
            tab_info = self.sections_manager.dynamic_tabs[name]
            widget = tab_info["widget"]
            self.connect_section_color_signals(widget)

        self.update_preview()

    def on_section_deleted(self, name):
        print(f"🗑️ Sección eliminada: {name}")
        self.update_preview()

    def on_sections_reordered(self, section_names):
        print(f"📄 Secciones reordenadas: {section_names}")
        self.update_preview()

    def closeEvent(self, event):
        if self.html_viewer:
            self.html_viewer.cleanup()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    try:
        from html_highlighter import HTMLHighlighter
        from viewer_html import HTMLPreviewPanel
        from general_config import GeneralConfigPanel
        print("✓ Todas las dependencias encontradas")
    except ImportError as e:
        print(f"❌ Error: {e}")
        return 1

    window = HTMLEditor()
    window.show()

    print("🚀 Editor iniciado correctamente")

    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
