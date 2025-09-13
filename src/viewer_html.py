import os
import tempfile
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QToolButton, 
    QTextEdit, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QUrl
from PySide6.QtGui import QFont, QDesktopServices
from PySide6.QtWebEngineWidgets import QWebEngineView

from html_highlighter import HTMLHighlighter


class HTMLPreviewPanel(QWidget):
    """Panel de vista previa HTML modular"""
    
    # Signals para comunicación con el editor principal
    save_requested = Signal()
    reload_requested = Signal()
    open_browser_requested = Signal(str)  # Envía la ruta del archivo HTML
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Directorio temporal para archivos HTML
        self.temp_dir = tempfile.mkdtemp()
        self.html_file_path = os.path.join(self.temp_dir, "index.html")
        
        # Estado de vista móvil
        self.is_mobile_view = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configurar la interfaz del panel de preview"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Barra de controles
        controls_bar = self.create_controls_bar()
        layout.addWidget(controls_bar, 0)
        
        # Tabs del preview
        self.preview_tabs = QTabWidget()
        layout.addWidget(self.preview_tabs, 1)
        
        # Tab 1: Visor web
        self.setup_viewer_tab()
        
        # Tab 2: Código HTML
        self.setup_html_source_tab()
    
    def create_controls_bar(self):
        """Crear barra de controles superior"""
        controls_bar = QWidget()
        controls_bar.setMaximumHeight(36)
        controls_layout = QHBoxLayout(controls_bar)
        controls_layout.setContentsMargins(6, 6, 6, 6)
        controls_layout.setSpacing(6)
        
        # Botón guardar
        self.save_btn = QToolButton()
        self.save_btn.setText("💾 Guardar")
        self.save_btn.setAutoRaise(True)
        self.save_btn.clicked.connect(self.save_requested.emit)
        
        # Botón recargar
        self.reload_btn = QToolButton()
        self.reload_btn.setText("🔄 Recargar")
        self.reload_btn.setAutoRaise(True)
        self.reload_btn.clicked.connect(self.reload_requested.emit)
        
        # Botón abrir en navegador
        self.browser_btn = QToolButton()
        self.browser_btn.setText("🌐 Abrir en navegador")
        self.browser_btn.setAutoRaise(True)
        self.browser_btn.clicked.connect(self._open_in_browser)
        
        # Botón vista móvil
        self.mobile_btn = QToolButton()
        self.mobile_btn.setText("📱 Vista Móvil")
        self.mobile_btn.setAutoRaise(True)
        self.mobile_btn.setCheckable(True)
        self.mobile_btn.clicked.connect(self.toggle_mobile_view)
        
        # Agregar botones al layout
        controls_layout.addWidget(self.save_btn)
        controls_layout.addWidget(self.reload_btn)
        controls_layout.addWidget(self.browser_btn)
        controls_layout.addWidget(self.mobile_btn)
        controls_layout.addStretch()
        
        return controls_bar
    
    def setup_viewer_tab(self):
        """Configurar tab del visor web"""
        viewer_widget = QWidget()
        viewer_layout = QVBoxLayout(viewer_widget)
        viewer_layout.setContentsMargins(0, 0, 0, 0)
        
        # WebEngine para mostrar HTML
        self.preview_browser = QWebEngineView()
        # Conectar signal para cambios de icono
        self.preview_browser.iconChanged.connect(self.on_favicon_changed)
        self.preview_browser.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.preview_browser.setContextMenuPolicy(Qt.NoContextMenu)
        viewer_layout.addWidget(self.preview_browser)
        
        self.preview_tabs.addTab(viewer_widget, "🖥️ Visor")
    
    def setup_html_source_tab(self):
        """Configurar tab del código fuente HTML"""
        html_widget = QWidget()
        html_layout = QVBoxLayout(html_widget)
        html_layout.setContentsMargins(8, 8, 8, 8)
        
        # Editor de texto para mostrar código HTML
        self.html_source_view = QTextEdit()
        self.html_source_view.setReadOnly(True)
        self.html_source_view.setFont(QFont("Consolas", 10))
        
        # Aplicar syntax highlighting
        self.html_highlighter = HTMLHighlighter(self.html_source_view.document())
        
        html_layout.addWidget(self.html_source_view)
        self.preview_tabs.addTab(html_widget, "📄 Código HTML")
    
    def update_preview(self, html_content):
        """Actualizar el preview con nuevo contenido HTML"""
        try:
            # Guardar HTML en archivo temporal
            with open(self.html_file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Actualizar visor web
            self.preview_browser.setHtml(html_content)
                        
            # Reset del icono de pestaña si no hay favicon
            if "<link rel=\"icon\"" not in html_content:
                from PySide6.QtGui import QIcon
                self.preview_tabs.setTabIcon(0, QIcon())  # Quitar icono de la pestaña

            # Actualizar código fuente
            self.html_source_view.setPlainText(html_content)
            
        except Exception as e:
            # Mostrar error en caso de fallo
            error_html = f"""
            <html>
            <body>
                <h1 style="color: red;">Error al actualizar preview</h1>
                <pre>{str(e)}</pre>
            </body>
            </html>
            """
            self.preview_browser.setHtml(error_html)
            self.html_source_view.setPlainText(f"Error: {str(e)}")
    
    def toggle_mobile_view(self):
        """Alternar entre vista móvil y desktop"""
        self.is_mobile_view = not self.is_mobile_view
        
        if self.is_mobile_view:
            # Activar vista móvil (375px de ancho - iPhone SE)
            self.mobile_btn.setText("💻 Vista Desktop")
            self.preview_browser.setMaximumWidth(375)
            self.preview_browser.setMinimumWidth(375)
        else:
            # Restaurar vista desktop
            self.mobile_btn.setText("📱 Vista Móvil")
            self.preview_browser.setMaximumWidth(16777215)  # QWIDGETSIZE_MAX
            self.preview_browser.setMinimumWidth(0)
    
    def _open_in_browser(self):
        """Abrir HTML en navegador externo"""
        if os.path.exists(self.html_file_path):
            self.open_browser_requested.emit(self.html_file_path)
    
    def get_html_file_path(self):
        """Obtener la ruta del archivo HTML temporal"""
        return self.html_file_path
    
    def cleanup(self):
        """Limpiar archivos temporales"""
        try:
            import shutil
            shutil.rmtree(self.temp_dir)
        except Exception:
            pass

    def on_favicon_changed(self, icon):
        """Actualizar icono de la pestaña cuando cambia el favicon"""
        if not icon.isNull():
            # Encontrar el índice de la pestaña del visor
            viewer_index = 0  # La primera pestaña es el visor
            self.preview_tabs.setTabIcon(viewer_index, icon)