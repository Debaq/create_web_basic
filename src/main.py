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

class HTMLGenerator:
    """Generador HTML simple"""
    
    def __init__(self, site_data, config_data=None):
        self.site_data = site_data
        self.config_data = config_data or {}
    
    def generate_html(self):
        """Genera HTML completo"""
        general = self.config_data.get("general", {})
        meta = self.config_data.get("meta", {})
        
        og = self.config_data.get("og", {})
        twitter = self.config_data.get("twitter", {})
        colors = self.config_data.get("colors", {})
        cdns = self.config_data.get("cdns", {})
        scripts = self.config_data.get("scripts", {})
        
        title = general.get("title", "Mi Sitio Web")
        description = general.get("description", "Descripción del sitio")
        lang = general.get("lang", "es")
        charset = general.get("charset", "UTF-8")
        
        html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
    <meta charset="{charset}">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{description}">
    {self.get_favicon_tag(general)}
    {self.get_meta_tags(meta)}
    {self.get_og_tags(og)}
    {self.get_twitter_tags(twitter)}
    {self.get_css_links(cdns)}
    {scripts.get("head", "")}
    <style>
        :root {{
            --primary: {colors.get('primary', '#007bff')};
            --secondary: {colors.get('secondary', '#6c757d')};
            --success: {colors.get('success', '#28a745')};
            --danger: {colors.get('danger', '#dc3545')};
            --warning: {colors.get('warning', '#ffc107')};
            --info: {colors.get('info', '#17a2b8')};
            --light: {colors.get('light', '#f8f9fa')};
            --dark: {colors.get('dark', '#343a40')};
        }}
        body {{ font-family: system-ui, sans-serif; line-height: 1.6; margin: 0; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ color: var(--primary); margin-bottom: 20px; }}
        .section {{ margin-bottom: 30px; padding: 20px; background: var(--light); border-radius: 8px; }}
        .colors {{ display: flex; gap: 10px; margin: 15px 0; }}
        .color {{ width: 40px; height: 40px; border-radius: 4px; border: 1px solid #ddd; }}
        .cdn-list {{ background: #e9ecef; padding: 15px; border-radius: 6px; margin: 15px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>
        <div class="section">
            <h2>Editor HTML Funcionando</h2>
            <p>{description}</p>
            {self.get_colors_display(colors)}
            {self.get_cdns_display(cdns)}
        </div>
    </div>
    {self.get_js_scripts(cdns)}
    {scripts.get("body", "")}
</body>
</html>"""
        return html
    
    def get_meta_tags(self, meta):
        tags = []
        if meta.get("keywords"):
            tags.append(f'<meta name="keywords" content="{meta["keywords"]}">')
        if meta.get("author"):
            tags.append(f'<meta name="author" content="{meta["author"]}">')
        if meta.get("canonical_url"):
            tags.append(f'<link rel="canonical" href="{meta["canonical_url"]}">')
        if meta.get("robots"):
            tags.append(f'<meta name="robots" content="{meta["robots"]}">')
        return "\n    ".join(tags)
    
    def get_og_tags(self, og):
        tags = []
        if og.get("title"):
            tags.append(f'<meta property="og:title" content="{og["title"]}">')
        if og.get("description"):
            tags.append(f'<meta property="og:description" content="{og["description"]}">')
        if og.get("image"):
            tags.append(f'<meta property="og:image" content="{og["image"]}">')
        if og.get("type"):
            tags.append(f'<meta property="og:type" content="{og["type"]}">')
        return "\n    ".join(tags)
    
    def get_twitter_tags(self, twitter):
        tags = []
        if twitter.get("card"):
            tags.append(f'<meta name="twitter:card" content="{twitter["card"]}">')
        if twitter.get("site"):
            tags.append(f'<meta name="twitter:site" content="{twitter["site"]}">')
        if twitter.get("creator"):
            tags.append(f'<meta name="twitter:creator" content="{twitter["creator"]}">')
        return "\n    ".join(tags)
    
    def get_css_links(self, cdns):
        links = []
        for cdn_key, cdn_data in cdns.items():
            if cdn_data.get("enabled") and cdn_data.get("type") == "css":
                links.append(f'<link rel="stylesheet" href="{cdn_data["url"]}">')
        return "\n    ".join(links)
    
    def get_js_scripts(self, cdns):
        scripts = []
        for cdn_key, cdn_data in cdns.items():
            if cdn_data.get("enabled") and cdn_data.get("type") == "js":
                scripts.append(f'    <script src="{cdn_data["url"]}"></script>')
        return "\n".join(scripts)
    
    def get_colors_display(self, colors):
        if not colors:
            return ""
        color_divs = []
        for key, value in colors.items():
            color_divs.append(f'<div class="color" style="background-color: {value};" title="{key}: {value}"></div>')
        return f'<div><strong>Colores:</strong><div class="colors">{"".join(color_divs)}</div></div>'
    
    def get_cdns_display(self, cdns):
        if not cdns:
            return ""
        active_cdns = [key for key, data in cdns.items() if data.get("enabled")]
        if not active_cdns:
            return '<div class="cdn-list"><strong>CDNs activos:</strong> Ninguno</div>'
        cdn_list = ", ".join([key.replace("_", " ").title() for key in active_cdns])
        return f'<div class="cdn-list"><strong>CDNs activos:</strong> {cdn_list}</div>'

    def get_favicon_tag(self, general):
        favicon_url = general.get("favicon", "")
        if favicon_url:
            return f'<link rel="icon" href="{favicon_url}">'
        return ""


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
        
        self.setup_ui()
        self.connect_signals()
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
        
        # Configuración general
        general_group = QGroupBox("Configuración General")
        general_layout = QVBoxLayout(general_group)
        
        self.general_config = GeneralConfigPanel()
        general_layout.addWidget(self.general_config)
        
        layout.addWidget(general_group)
        
        # Tabs para configuración
        self.config_tabs = QTabWidget()
        layout.addWidget(self.config_tabs)

        # Tab de secciones (usando el nuevo gestor)
        self.sections_manager = SectionsManager()
        self.sections_manager.set_tabs_widget(self.config_tabs)
        self.config_tabs.addTab(self.sections_manager, "Secciones")
        
        # Panel preview
        self.html_viewer = HTMLPreviewPanel()
        splitter.addWidget(self.html_viewer)
        
        splitter.setSizes([580, 820])
    
    def connect_signals(self):
        if self.html_viewer:
            self.html_viewer.save_requested.connect(self.save_project)
            self.html_viewer.reload_requested.connect(self.reload_preview)
            self.html_viewer.open_browser_requested.connect(self.open_in_browser)
        
        if self.general_config:
            self.general_config.config_changed.connect(self.on_config_changed)

        # Signals del gestor de secciones
        self.sections_manager.section_created.connect(self.on_section_created)
        self.sections_manager.section_deleted.connect(self.on_section_deleted)
        self.sections_manager.sections_reordered.connect(self.on_sections_reordered)
    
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
            config_data = {}
            if self.general_config:
                config_data = self.general_config.get_config_data()
            
            generator = HTMLGenerator(self.site_data, config_data)
            html_content = generator.generate_html()
            
            if self.html_viewer:
                self.html_viewer.update_preview(html_content)
        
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
        print(f"📄 Sección creada: {name} ({section_type})")
        self.update_preview()

    def on_section_deleted(self, name):
        print(f"🗑️ Sección eliminada: {name}")
        self.update_preview()

    def on_sections_reordered(self, section_names):
        print(f"🔄 Secciones reordenadas: {section_names}")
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