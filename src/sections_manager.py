from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QPushButton, 
    QListWidgetItem, QInputDialog, QMessageBox, QGroupBox, QLabel,
    QTabWidget
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon
from header_config import HeaderConfigPanel
from hero_config import HeroConfigPanel
from cards_config import CardsConfigPanel
from timeline_config import TimelineConfigPanel
from footer_config import FooterConfigPanel

class SectionItem:
    """Representa una sección individual"""
    
    def __init__(self, section_type, name, is_unique=False, fixed_position=False):
        self.section_type = section_type  # "header", "hero", "cards", etc.
        self.name = name  # Nombre mostrado al usuario
        self.is_unique = is_unique  # Si solo puede haber una instancia
        self.fixed_position = fixed_position  # Si no se puede mover
        self.config_data = {}  # Configuración específica de la sección


class SectionsManager(QWidget):
    """Gestor principal de secciones"""
    
    # Signal emitido cuando se crea/elimina una sección
    section_created = Signal(str, str)  # name, section_type
    section_deleted = Signal(str)  # name
    sections_reordered = Signal(list)  # lista de nombres en nuevo orden
    
    def __init__(self, main_editor=None, parent=None):
        super().__init__(parent)
        self.main_editor = main_editor  # AGREGAR ESTA LÍNEA
        # Tipos de secciones disponibles
        self.section_types = {
            "header": {
                "display_name": "Header",
                "unique": True,
                "fixed_position": True,
                "description": "Cabecera del sitio"
            },
            "hero": {
                "display_name": "Hero",
                "unique": True,
                "fixed_position": False,
                "description": "Sección principal destacada"
            },
            "cards": {
                "display_name": "Cards",
                "unique": False,
                "fixed_position": False,
                "description": "Sección con tarjetas"
            },
            "timeline": {
                "display_name": "Timeline",
                "unique": False,
                "fixed_position": False,
                "description": "Línea de tiempo"
            },
            "gallery": {
                "display_name": "Galería",
                "unique": False,
                "fixed_position": False,
                "description": "Galería de imágenes"
            },
            "footer": {
                "display_name": "Footer",
                "unique": True,
                "fixed_position": True,
                "description": "Pie de página"
            },
            "sidebar_left": {
                "display_name": "Menu Lateral Izquierdo",
                "unique": True,
                "fixed_position": True,
                "description": "Barra lateral izquierda"
            },
            "sidebar_right": {
                "display_name": "Menu Lateral Derecho",
                "unique": True,
                "fixed_position": True,
                "description": "Barra lateral derecha"
            }
        }
        
        # Lista de secciones activas
        self.active_sections = []
        
        # Referencias a tabs dinámicos
        self.dynamic_tabs = {}
        self.tabs_widget = None
        
        self.setup_ui()
        self.connect_signals()
    
    def set_tabs_widget(self, tabs_widget):
        """Establecer referencia al QTabWidget principal"""
        self.tabs_widget = tabs_widget
    
    def setup_ui(self):
        """Configurar la interfaz del gestor de secciones"""
        layout = QVBoxLayout(self)
        
        # Título
        title = QLabel("Gestión de Secciones")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Layout horizontal para dos columnas
        main_layout = QHBoxLayout()
        layout.addLayout(main_layout)
        
        # Columna izquierda: Tipos disponibles
        left_group = QGroupBox("Tipos Disponibles")
        left_layout = QVBoxLayout(left_group)
        
        self.available_list = QListWidget()
        self.populate_available_list()
        left_layout.addWidget(self.available_list)
        
        self.add_button = QPushButton("Agregar Sección")
        self.add_button.setStyleSheet("padding: 8px; font-weight: bold;")
        left_layout.addWidget(self.add_button)
        
        main_layout.addWidget(left_group)
        
        # Columna derecha: Secciones activas
        right_group = QGroupBox("Secciones Activas")
        right_layout = QVBoxLayout(right_group)
        
        self.active_list = QListWidget()
        right_layout.addWidget(self.active_list)
        
        # Botones de control
        controls_layout = QHBoxLayout()
        
        self.move_up_button = QPushButton("↑ Subir")
        self.move_down_button = QPushButton("↓ Bajar")
        self.delete_button = QPushButton("Eliminar")
        
        self.move_up_button.setEnabled(False)
        self.move_down_button.setEnabled(False)
        self.delete_button.setEnabled(False)
        
        controls_layout.addWidget(self.move_up_button)
        controls_layout.addWidget(self.move_down_button)
        controls_layout.addWidget(self.delete_button)
        
        right_layout.addLayout(controls_layout)
        
        main_layout.addWidget(right_group)
        
        # Info
        info_label = QLabel("Tip: Las secciones Header, Footer y barras laterales tienen posición fija.")
        info_label.setStyleSheet("color: #666; font-size: 12px; margin-top: 10px;")
        layout.addWidget(info_label)
    
    def populate_available_list(self):
        """Poblar la lista de tipos disponibles"""
        for section_type, info in self.section_types.items():
            item = QListWidgetItem(f"{info['display_name']} - {info['description']}")
            item.setData(Qt.UserRole, section_type)
            self.available_list.addItem(item)
    
    def connect_signals(self):
        """Conectar signals"""
        self.add_button.clicked.connect(self.add_section)
        self.delete_button.clicked.connect(self.delete_section)
        self.move_up_button.clicked.connect(self.move_section_up)
        self.move_down_button.clicked.connect(self.move_section_down)
        self.active_list.itemSelectionChanged.connect(self.on_selection_changed)
        self.active_list.itemDoubleClicked.connect(self.edit_section_name)  
        self.update_header_sections()

    def add_section(self):
        """Agregar una nueva sección"""
        current_item = self.available_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Advertencia", "Selecciona un tipo de sección para agregar.")
            return
        
        section_type = current_item.data(Qt.UserRole)
        section_info = self.section_types[section_type]
        
        # Verificar si es única y ya existe
        if section_info["unique"]:
            for section in self.active_sections:
                if section.section_type == section_type:
                    QMessageBox.warning(
                        self, 
                        "Sección única", 
                        f"Ya existe una sección de tipo '{section_info['display_name']}'. Solo se permite una."
                    )
                    return
        
        # Obtener nombre para la sección
        if section_info["unique"]:
            # Para secciones únicas, usar el nombre del tipo
            section_name = section_info["display_name"]
        else:
            # Para secciones múltiples, pedir nombre al usuario con numeración inteligente
            suggested_name = self.get_next_section_name(section_type)
            section_name, ok = QInputDialog.getText(
                self,
                "Nombre de la sección",
                f"Ingresa un nombre para la sección '{section_info['display_name']}':",
                text=suggested_name
            )

            
            if not ok or not section_name.strip():
                return
            
            section_name = section_name.strip()
            
            # Verificar que el nombre no esté duplicado
            for section in self.active_sections:
                if section.name == section_name:
                    QMessageBox.warning(
                        self,
                        "Nombre duplicado",
                        f"Ya existe una sección con el nombre '{section_name}'. Usa un nombre diferente."
                    )
                    return
        
        # Crear la sección
        new_section = SectionItem(
            section_type=section_type,
            name=section_name,
            is_unique=section_info["unique"],
            fixed_position=section_info["fixed_position"]
        )
        
        self.active_sections.append(new_section)
        self.update_active_list()
        self.create_section_tab(new_section)
        
        # Emitir signal
        self.section_created.emit(section_name, section_type)
        self.update_header_sections()
    
    def delete_section(self):
        """Eliminar la sección seleccionada"""
        current_row = self.active_list.currentRow()
        if current_row < 0:
            return
        
        section = self.active_sections[current_row]
        
        # Confirmar eliminación
        reply = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Estás seguro de que quieres eliminar la sección '{section.name}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Eliminar tab dinámico
            self.remove_section_tab(section.name)
            
            # Eliminar de la lista
            self.active_sections.pop(current_row)
            self.update_active_list()
            
            # Emitir signal
            self.section_deleted.emit(section.name)
    
    def move_section_up(self):
        """Mover sección hacia arriba"""
        current_row = self.active_list.currentRow()
        if current_row <= 0:
            return
        
        section = self.active_sections[current_row]
        if section.fixed_position:
            QMessageBox.information(
                self,
                "Posición fija",
                f"La sección '{section.name}' tiene posición fija y no se puede mover."
            )
            return
        
        # Intercambiar posiciones
        self.active_sections[current_row], self.active_sections[current_row - 1] = \
            self.active_sections[current_row - 1], self.active_sections[current_row]
        
        self.update_active_list()
        self.active_list.setCurrentRow(current_row - 1)
        
        # Emitir signal de reordenamiento
        section_names = [s.name for s in self.active_sections]
        self.sections_reordered.emit(section_names)
        self.update_header_sections()   

    def move_section_down(self):
        """Mover sección hacia abajo"""
        current_row = self.active_list.currentRow()
        if current_row < 0 or current_row >= len(self.active_sections) - 1:
            return
        
        section = self.active_sections[current_row]
        if section.fixed_position:
            QMessageBox.information(
                self,
                "Posición fija",
                f"La sección '{section.name}' tiene posición fija y no se puede mover."
            )
            return
        
        # Intercambiar posiciones
        self.active_sections[current_row], self.active_sections[current_row + 1] = \
            self.active_sections[current_row + 1], self.active_sections[current_row]
        
        self.update_active_list()
        self.active_list.setCurrentRow(current_row + 1)
        
        # Emitir signal de reordenamiento
        section_names = [s.name for s in self.active_sections]
        self.sections_reordered.emit(section_names)
        self.update_header_sections()
    
    def update_active_list(self):
        """Actualizar la lista de secciones activas"""
        self.active_list.clear()
        
        for section in self.active_sections:
            display_text = f"{section.name}"
            if not section.is_unique:
                display_text += f" ({self.section_types[section.section_type]['display_name']})"
            
            if section.fixed_position:
                display_text += " [Fija]"
            
            item = QListWidgetItem(display_text)
            item.setData(Qt.UserRole, section)
            self.active_list.addItem(item)
    
    def on_selection_changed(self):
        """Manejar cambio de selección en lista activa"""
        current_row = self.active_list.currentRow()
        has_selection = current_row >= 0
        
        self.delete_button.setEnabled(has_selection)
        
        if has_selection:
            section = self.active_sections[current_row]
            can_move = not section.fixed_position
            
            self.move_up_button.setEnabled(can_move and current_row > 0)
            self.move_down_button.setEnabled(can_move and current_row < len(self.active_sections) - 1)
        else:
            self.move_up_button.setEnabled(False)
            self.move_down_button.setEnabled(False)
    
    def create_section_tab(self, section):
        """Crear tab dinámico para una sección"""
        if not self.tabs_widget:
            return

        # Crear widget específico según el tipo de sección
        if section.section_type == "header":
                # Crear panel de configuración del header
                tab_widget = HeaderConfigPanel(
                    active_cdns=getattr(self.parent(), 'active_cdns', {}),
                    active_sections=self.active_sections
                )
                # Conectar signal de cambios
                tab_widget.config_changed.connect(self.on_header_config_changed)
                # NUEVO: Conectar sincronización de colores
                tab_widget.color_changed.connect(self.on_section_color_changed)



        elif section.section_type == "hero":
            # Crear panel de configuración del hero
            tab_widget = HeroConfigPanel(
                active_cdns=getattr(self.parent(), 'active_cdns', {})
            )
            # Conectar signal de cambios
            tab_widget.config_changed.connect(self.on_hero_config_changed)
        elif section.section_type == "cards":
            tab_widget = CardsConfigPanel(
                active_cdns=getattr(self.parent(), 'active_cdns', {})
            )
            tab_widget.config_changed.connect(self.on_cards_config_changed)
        elif section.section_type == "timeline":
            tab_widget = TimelineConfigPanel(
                active_cdns=getattr(self.parent(), 'active_cdns', {})
            )
            tab_widget.config_changed.connect(self.on_timeline_config_changed)
        elif section.section_type == "footer":
            tab_widget = FooterConfigPanel(
                active_cdns=getattr(self.parent(), 'active_cdns', {})
            )
            tab_widget.config_changed.connect(self.on_footer_config_changed)
        else:
            # Widget genérico para otras secciones
            tab_widget = QWidget()
            tab_layout = QVBoxLayout(tab_widget)
            placeholder = QLabel(f"Configuración de '{section.name}'\n\n(Próximamente)")
            placeholder.setAlignment(Qt.AlignCenter)
            placeholder.setStyleSheet("color: #666; font-size: 14px;")
            tab_layout.addWidget(placeholder)

        # Agregar tab
        tab_index = self.tabs_widget.addTab(tab_widget, section.name)

        # Guardar referencia
        self.dynamic_tabs[section.name] = {
            "widget": tab_widget,
            "index": tab_index
        }



    def on_footer_config_changed(self, config_data):
        """Manejar cambios en la configuración del footer"""
        for section in self.active_sections:
            if section.section_type == "footer":
                section.config_data = config_data
                break

        if self.main_editor:
            self.main_editor.update_preview()

        print("🔻 Configuración del footer actualizada")


    def on_timeline_config_changed(self, config_data):
        """Manejar cambios en configuración del timeline"""
        # Encontrar la sección timeline y actualizar su configuración
        for section in self.active_sections:
            if section.section_type == "timeline":
                section.config_data = config_data
                break
        
        # Actualizar preview
        if self.main_editor:
            self.main_editor.update_preview()
        
        print("⏱️ Configuración del timeline actualizada")
        
    def on_cards_config_changed(self, config_data):
        """Manejar cambios en configuración de cards"""
        # Encontrar la sección cards y actualizar su configuración
        for section in self.active_sections:
            if section.section_type == "cards":
                section.config_data = config_data
                break
        
        # Actualizar preview
        if self.main_editor:
            self.main_editor.update_preview()
    
        print("🃏 Configuración de cards actualizada")
        
    def on_hero_config_changed(self, config_data):
        """Manejar cambios en configuración del hero"""
        # Encontrar la sección hero y actualizar su configuración
        for section in self.active_sections:
            if section.section_type == "hero":
                section.config_data = config_data
                break
        
        # Actualizar preview
        if self.main_editor:
            self.main_editor.update_preview()
        
        print(f"🎨 Configuración del hero actualizada")

    def on_header_config_changed(self, config_data):
        for section in self.active_sections:
            if section.section_type == "header":
                section.config_data = config_data
                break
        
        # CAMBIAR ESTA LÍNEA:
        if self.main_editor:
            self.main_editor.update_preview()
        
        print(f"🏠 Configuración del header actualizada")

    def update_header_sections(self):
        """Actualizar secciones en todos los headers activos"""
        for section_name, tab_info in self.dynamic_tabs.items():
            widget = tab_info["widget"]
            if isinstance(widget, HeaderConfigPanel):
                widget.update_sections(self.active_sections)

    def remove_section_tab(self, section_name):
        """Eliminar tab dinámico de una sección"""
        if section_name in self.dynamic_tabs and self.tabs_widget:
            tab_info = self.dynamic_tabs[section_name]
            self.tabs_widget.removeTab(tab_info["index"])
            del self.dynamic_tabs[section_name]
            
            # Actualizar índices de tabs restantes
            for name, info in self.dynamic_tabs.items():
                if info["index"] > tab_info["index"]:
                    info["index"] -= 1
    
    def get_sections_data(self):
        """Obtener datos de todas las secciones"""
        return [
            {
                "name": section.name,
                "type": section.section_type,
                "config": section.config_data
            }
            for section in self.active_sections
        ]
    
    def get_next_section_name(self, section_type):
        """Obtener el siguiente nombre disponible para un tipo de sección"""
        base_name = "Sección"
        existing_names = [s.name for s in self.active_sections]
        
        # Buscar el número más bajo disponible
        for i in range(1, len(existing_names) + 2):
            candidate_name = f"{base_name}{i}"
            if candidate_name not in existing_names:
                return candidate_name
        
        return f"{base_name}1"  # Fallback

    def edit_section_name(self, item):
        """Editar nombre de sección mediante doble clic"""
        current_row = self.active_list.row(item)
        section = self.active_sections[current_row]
        
        # No permitir editar nombres de secciones únicas
        if section.is_unique:
            return
        
        old_name = section.name
        new_name, ok = QInputDialog.getText(
            self,
            "Editar nombre",
            "Nuevo nombre para la sección:",
            text=old_name
        )
        
        if not ok or not new_name.strip() or new_name.strip() == old_name:
            return
        
        new_name = new_name.strip()
        
        # Verificar que el nombre no esté duplicado
        for other_section in self.active_sections:
            if other_section.name == new_name:
                QMessageBox.warning(
                    self,
                    "Nombre duplicado",
                    f"Ya existe una sección con el nombre '{new_name}'"
                )
                return
        
        # Actualizar nombre
        old_tab_name = section.name
        section.name = new_name
        
        # Actualizar UI
        self.update_active_list()
        
        # Actualizar tab si existe
        if old_tab_name in self.dynamic_tabs and self.tabs_widget:
            tab_info = self.dynamic_tabs[old_tab_name]
            self.tabs_widget.setTabText(tab_info["index"], new_name)
            
            # Actualizar diccionario de tabs
            self.dynamic_tabs[new_name] = self.dynamic_tabs.pop(old_tab_name)

    def on_section_color_changed(self, section_type, color_key, color_value):
        """Recibir cambio de color desde una sección y enviarlo al general"""
        if self.main_editor and hasattr(self.main_editor, 'general_config'):
            self.main_editor.general_config.receive_section_color_change(
                section_type, color_key, color_value
            )
