from PySide6.QtWidgets import QLineEdit, QTextEdit
from PySide6.QtCore import Signal
from ui_tools import IconPickerDialog


class IconLineEdit(QLineEdit):
    """QLineEdit con selector de iconos integrado en menú contextual"""
    
    icon_inserted = Signal(str)  # Emite el icono insertado
    
    def __init__(self, text="", active_cdns=None, parent=None):
        super().__init__(text, parent)
        self.active_cdns = active_cdns or {}
    
    def contextMenuEvent(self, event):
        """Personalizar menú contextual"""
        menu = self.createStandardContextMenu()
        menu.addSeparator()
        
        icon_action = menu.addAction("🔍 Seleccionar icono...")
        icon_action.triggered.connect(self.open_icon_picker)
        
        menu.exec(event.globalPos())
    
    def open_icon_picker(self):
        """Abrir selector de iconos"""
        dialog = IconPickerDialog(self.active_cdns, self)
        dialog.icon_selected.connect(self.on_icon_selected)
        dialog.show()
    
    def on_icon_selected(self, icon):
        """Cuando se selecciona un icono, insertarlo en la posición del cursor"""
        cursor_position = self.cursorPosition()
        current_text = self.text()
        
        # Insertar icono en la posición del cursor
        new_text = current_text[:cursor_position] + icon + current_text[cursor_position:]
        self.setText(new_text)
        
        # Mover cursor después del icono insertado
        self.setCursorPosition(cursor_position + len(icon))
        
        # Emitir signal
        self.icon_inserted.emit(icon)
    
    def update_active_cdns(self, active_cdns):
        """Actualizar CDNs activos"""
        self.active_cdns = active_cdns


class IconTextEdit(QTextEdit):
    """QTextEdit con selector de iconos integrado en menú contextual"""
    
    icon_inserted = Signal(str)  # Emite el icono insertado
    
    def __init__(self, text="", active_cdns=None, parent=None):
        super().__init__(parent)
        if text:
            self.setPlainText(text)
        self.active_cdns = active_cdns or {}
    
    def contextMenuEvent(self, event):
        """Personalizar menú contextual"""
        menu = self.createStandardContextMenu()
        menu.addSeparator()
        
        icon_action = menu.addAction("🔍 Seleccionar icono...")
        icon_action.triggered.connect(self.open_icon_picker)
        
        menu.exec(event.globalPos())
    
    def open_icon_picker(self):
        """Abrir selector de iconos"""
        dialog = IconPickerDialog(self.active_cdns, self)
        dialog.icon_selected.connect(self.on_icon_selected)
        dialog.show()
    
    def on_icon_selected(self, icon):
        """Cuando se selecciona un icono, insertarlo en la posición del cursor"""
        cursor = self.textCursor()
        
        # Insertar icono en la posición actual del cursor
        cursor.insertText(icon)
        
        # El cursor ya queda posicionado después del texto insertado automáticamente
        
        # Emitir signal
        self.icon_inserted.emit(icon)
    
    def update_active_cdns(self, active_cdns):
        """Actualizar CDNs activos"""
        self.active_cdns = active_cdns