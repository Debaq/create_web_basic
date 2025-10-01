import os
import tempfile

from PySide6.QtCore import QRect, Qt, QUrl, Signal, QSize
from PySide6.QtGui import QColor, QDesktopServices, QFont, QPainter, QTextCursor, QTextFormat
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPlainTextEdit,
    QSizePolicy,
    QTabWidget,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from html_highlighter import HTMLHighlighter


class LineNumberArea(QWidget):
    """Panel lateral para números de línea y marcadores de error"""
    
    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor
        self.errors = {}  # {line_number: error_message}
    
    def set_errors(self, errors):
        """Establecer errores por línea"""
        self.errors = {}
        for error in errors:
            self.errors[error.line] = error.message
        self.update()
    
    def sizeHint(self):
        return QSize(self.code_editor.line_number_area_width(), 0)
    
    def paintEvent(self, event):
        self.code_editor.line_number_area_paint_event(event)


class CodeEditor(QPlainTextEdit):
    """Editor de código con números de línea y marcadores de error"""
    
    def __init__(self):
        super().__init__()
        
        self.line_number_area = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        
        self.update_line_number_area_width(0)
        self.highlight_current_line()
    
    def set_errors(self, errors):
        """Establecer errores para mostrar marcadores"""
        self.line_number_area.set_errors(errors)
    
    def line_number_area_width(self):
        digits = 1
        max_num = max(1, self.blockCount())
        while max_num >= 10:
            max_num //= 10
            digits += 1
        
        space = 3 + self.fontMetrics().horizontalAdvance('9') * digits + 20  # +20 para marcadores
        return space
    
    def update_line_number_area_width(self, newBlockCount):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)
    
    def update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))
    
    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor(240, 240, 240))
        
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        bottom = top + self.blockBoundingRect(block).height()
        
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                line_number = block_number + 1
                
                # Dibujar número de línea
                painter.setPen(QColor(120, 120, 120))
                painter.drawText(0, int(top), self.line_number_area.width() - 20, 
                               self.fontMetrics().height(), Qt.AlignRight, str(line_number))
                
                # Dibujar marcador de error si existe
                if line_number in self.line_number_area.errors:
                    painter.setPen(QColor(220, 50, 50))
                    painter.setBrush(QColor(220, 50, 50))
                    painter.drawEllipse(self.line_number_area.width() - 15, 
                                      int(top + self.fontMetrics().height() // 2 - 3), 6, 6)
            
            block = block.next()
            top = bottom
            bottom = top + self.blockBoundingRect(block).height()
            block_number += 1
    
    def highlight_current_line(self):
        extra_selections = []
        
        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            line_color = QColor(Qt.yellow).lighter(160)
            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextFormat.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)
        
        self.setExtraSelections(extra_selections)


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
        
        self.preview_tabs.addTab(viewer_widget, "🖥️ Web Preview (Mi Sitio Web)")

    def setup_html_source_tab(self):
        """Configurar tab del código fuente HTML"""
        html_widget = QWidget()
        html_layout = QVBoxLayout(html_widget)
        html_layout.setContentsMargins(8, 8, 8, 8)
        
        # Editor de código con números de línea y marcadores de error
        self.html_source_view = CodeEditor()
        self.html_source_view.setReadOnly(True)
        self.html_source_view.setFont(QFont("Consolas", 10))
        
        # Aplicar syntax highlighting
        self.html_highlighter = HTMLHighlighter(self.html_source_view.document())
        
        html_layout.addWidget(self.html_source_view)
        self.preview_tabs.addTab(html_widget, "📄 Código HTML")
    
    def update_preview(self, html_content, errors=None):
        """Actualizar el preview con nuevo contenido HTML"""
        print("🔄 Iniciando update_preview...")

        try:
            # Guardar HTML en archivo temporal
            print("💾 Guardando HTML en archivo temporal...")
            with open(self.html_file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)

            self.preview_browser.setHtml(html_content)

            # Reset del icono de pestaña si no hay favicon
            if "<link rel=\"icon\"" not in html_content:
                from PySide6.QtGui import QIcon
                self.preview_tabs.setTabIcon(0, QIcon())  # Quitar icono de la pestaña

            # Actualizar código fuente
            self.html_source_view.setPlainText(html_content)

            try:
                # Buscar el título en el HTML content
                import re

                # Mostrar una muestra del HTML para debug
                html_sample = html_content[:500] + "..." if len(html_content) > 500 else html_content

                title_match = re.search(r'<title>(.*?)</title>', html_content, re.IGNORECASE | re.DOTALL)

                if title_match:
                    site_title = title_match.group(1).strip()
                    new_tab_title = f"🖥️ Web Preview ({site_title})"
                    self.preview_tabs.setTabText(0, new_tab_title)
                else:
                    self.preview_tabs.setTabText(0, "🖥️ Web Preview (Sin título)")

            except Exception as e:
                print(f"❌ Error al extraer título: {e}")
                print(f"❌ Tipo de error: {type(e).__name__}")
                self.preview_tabs.setTabText(0, "🖥️ Web Preview (Error)")

        except Exception as e:
            print(f"❌ Error general en update_preview: {e}")
            print(f"❌ Tipo de error: {type(e).__name__}")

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

        # Mostrar errores en marcadores de línea
        print("🔍 Procesando errores de línea...")
        if errors:
            print(f"⚠️ Se encontraron {len(errors)} errores")
            self.html_source_view.set_errors(errors)
        else:
            print("✅ No hay errores de línea")
            self.html_source_view.set_errors([])

        print("🏁 update_preview completado")
            
    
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
