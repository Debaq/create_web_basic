from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QPushButton,
    QListWidgetItem, QInputDialog, QMessageBox, QGroupBox, QLabel,
    QTabWidget, QSplitter, QCheckBox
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


class ComponentItem:
    """Representa un componente individual (elementos flotantes)"""

    def __init__(self, component_type, name, is_unique=True):
        self.component_type = component_type  # "fab", "chat", "cookie_banner", etc.
        self.name = name  # Nombre mostrado al usuario
        self.is_unique = is_unique  # Si solo puede haber una instancia
        self.enabled = False  # Si está activo o no
        self.config_data = {}  # Configuración específica del componente


class SectionsManager(QWidget):
    """Gestor principal de secciones y componentes"""

    # Signals para secciones
    section_created = Signal(str, str)  # name, section_type
    section_deleted = Signal(str)  # name
    sections_reordered = Signal(list)  # lista de nombres en nuevo orden

    # Signals para componentes
    component_enabled = Signal(str, str)  # name, component_type
    component_disabled = Signal(str)  # name
    component_config_changed = Signal(str, dict)  # name, config_data

    def __init__(self, main_editor=None, parent=None):
        super().__init__(parent)
        self.main_editor = main_editor

        # Tipos de secciones disponibles (EXPANDIDO)
        self.section_types = {
            # Secciones básicas existentes
            "header": {
                "display_name": "Header",
                "unique": True,
                "fixed_position": True,
                "description": "Cabecera del sitio",
                "force_top": True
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
                "description": "Pie de página",
                "force_bottom": True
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
            },

            # NUEVAS SECCIONES
            "testimonials": {
                "display_name": "Testimonios",
                "unique": False,
                "fixed_position": False,
                "description": "Sección de testimonios y reseñas"
            },
            "pricing": {
                "display_name": "Precios",
                "unique": False,
                "fixed_position": False,
                "description": "Tablas de precios y planes"
            },
            "features": {
                "display_name": "Características",
                "unique": False,
                "fixed_position": False,
                "description": "Grid de características y ventajas"
            },
            "before_after": {
                "display_name": "Antes/Después",
                "unique": False,
                "fixed_position": False,
                "description": "Slider comparativo antes/después"
            },
            "newsletter": {
                "display_name": "Newsletter",
                "unique": False,
                "fixed_position": False,
                "description": "Sección de suscripción newsletter"
            },
            "social_feed": {
                "display_name": "Feed Social",
                "unique": False,
                "fixed_position": False,
                "description": "Feed de redes sociales"
            },
            "stats": {
                "display_name": "Estadísticas",
                "unique": False,
                "fixed_position": False,
                "description": "Contadores y barras de progreso"
            },
            "team": {
                "display_name": "Equipo",
                "unique": False,
                "fixed_position": False,
                "description": "Sección del equipo"
            },
            "contact": {
                "display_name": "Contacto",
                "unique": False,
                "fixed_position": False,
                "description": "Formulario de contacto"
            },
            "faq": {
                "display_name": "FAQ",
                "unique": False,
                "fixed_position": False,
                "description": "Preguntas frecuentes"
            }
        }

        # Tipos de componentes disponibles (NUEVO)
        self.component_types = {
            "fab": {
                "display_name": "FAB (Botón Flotante)",
                "unique": True,
                "description": "Botón de acción flotante"
            },
            "chat_widget": {
                "display_name": "Chat Widget",
                "unique": True,
                "description": "Widget de chat en vivo"
            },
            "cookie_banner": {
                "display_name": "Banner de Cookies",
                "unique": True,
                "description": "Banner de políticas de cookies"
            },
            "notifications": {
                "display_name": "Sistema de Notificaciones",
                "unique": True,
                "description": "Toasts y notificaciones"
            },
            "modal_system": {
                "display_name": "Sistema de Modales",
                "unique": True,
                "description": "Ventanas modales y popups"
            },
            "loading_overlay": {
                "display_name": "Overlay de Carga",
                "unique": True,
                "description": "Pantalla de carga"
            },
            "back_to_top": {
                "display_name": "Volver Arriba",
                "unique": True,
                "description": "Botón volver al inicio"
            }
        }

        # Listas de elementos activos
        self.active_sections = []
        self.active_components = []

        # Referencias a tabs dinámicos
        self.dynamic_tabs = {}
        self.tabs_widget = None

        self.setup_ui()
        self.connect_signals()

    def set_tabs_widget(self, tabs_widget):
        """Establecer referencia al QTabWidget principal"""
        self.tabs_widget = tabs_widget

    def setup_ui(self):
        """Configurar la interfaz del gestor"""
        layout = QVBoxLayout(self)

        # Título principal
        title = QLabel("Gestión de Secciones y Componentes")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # Splitter vertical para separar secciones y componentes
        splitter = QSplitter(Qt.Vertical)
        layout.addWidget(splitter)

        # ===== ÁREA DE SECCIONES (ARRIBA) =====
        sections_widget = self.create_sections_area()
        splitter.addWidget(sections_widget)

        # ===== ÁREA DE COMPONENTES (ABAJO) =====
        components_widget = self.create_components_area()
        splitter.addWidget(components_widget)

        # Ajustar tamaños: 70% secciones, 30% componentes
        splitter.setSizes([700, 300])

        # Info general
        info_label = QLabel("💡 Las secciones Header y Footer se mantienen automáticamente en sus posiciones fijas.")
        info_label.setStyleSheet("color: #666; font-size: 12px; margin-top: 10px;")
        layout.addWidget(info_label)

    def create_sections_area(self):
        """Crear área de gestión de secciones"""
        sections_widget = QWidget()
        layout = QVBoxLayout(sections_widget)

        # Título del área
        title = QLabel("📄 SECCIONES")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #333; margin-bottom: 5px;")
        layout.addWidget(title)

        # Layout horizontal para dos columnas
        main_layout = QHBoxLayout()
        layout.addLayout(main_layout)

        # Columna izquierda: Tipos disponibles
        left_group = QGroupBox("Tipos Disponibles")
        left_layout = QVBoxLayout(left_group)

        self.available_sections_list = QListWidget()
        self.populate_available_sections()
        left_layout.addWidget(self.available_sections_list)

        self.add_section_button = QPushButton("➕ Agregar Sección")
        self.add_section_button.setStyleSheet("padding: 8px; font-weight: bold; background: #007bff; color: white;")
        left_layout.addWidget(self.add_section_button)

        main_layout.addWidget(left_group)

        # Columna derecha: Secciones activas
        right_group = QGroupBox("Secciones Activas")
        right_layout = QVBoxLayout(right_group)

        self.active_sections_list = QListWidget()
        right_layout.addWidget(self.active_sections_list)

        # Botones de control
        controls_layout = QHBoxLayout()

        self.move_up_button = QPushButton("⬆️ Subir")
        self.move_down_button = QPushButton("⬇️ Bajar")
        self.delete_section_button = QPushButton("🗑️ Eliminar")

        self.move_up_button.setEnabled(False)
        self.move_down_button.setEnabled(False)
        self.delete_section_button.setEnabled(False)

        controls_layout.addWidget(self.move_up_button)
        controls_layout.addWidget(self.move_down_button)
        controls_layout.addWidget(self.delete_section_button)

        right_layout.addLayout(controls_layout)
        main_layout.addWidget(right_group)

        return sections_widget

    def create_components_area(self):
        """Crear área de gestión de componentes"""
        components_widget = QWidget()
        layout = QVBoxLayout(components_widget)

        # Título del área
        title = QLabel("🔧 COMPONENTES")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #333; margin-bottom: 5px;")
        layout.addWidget(title)

        # Layout horizontal para dos columnas
        main_layout = QHBoxLayout()
        layout.addLayout(main_layout)

        # Columna izquierda: Tipos disponibles
        left_group = QGroupBox("Componentes Disponibles")
        left_layout = QVBoxLayout(left_group)

        self.available_components_list = QListWidget()
        self.populate_available_components()
        left_layout.addWidget(self.available_components_list)

        main_layout.addWidget(left_group)

        # Columna derecha: Componentes activos
        right_group = QGroupBox("Componentes Activos")
        right_layout = QVBoxLayout(right_group)

        self.active_components_list = QListWidget()
        right_layout.addWidget(self.active_components_list)

        # Botones de control para componentes
        component_controls_layout = QHBoxLayout()

        self.toggle_component_button = QPushButton("🔄 Activar/Desactivar")
        self.delete_component_button = QPushButton("🗑️ Eliminar")

        self.toggle_component_button.setEnabled(False)
        self.delete_component_button.setEnabled(False)

        component_controls_layout.addWidget(self.toggle_component_button)
        component_controls_layout.addWidget(self.delete_component_button)

        right_layout.addLayout(component_controls_layout)

        # Nota para componentes
        note = QLabel("💡 Doble clic para activar/desactivar • Botones para más control")
        note.setStyleSheet("color: #666; font-size: 11px; font-style: italic;")
        right_layout.addWidget(note)

        main_layout.addWidget(right_group)

        return components_widget

    def populate_available_sections(self):
        """Poblar la lista de tipos de secciones disponibles"""
        for section_type, info in self.section_types.items():
            item = QListWidgetItem(f"{info['display_name']} - {info['description']}")
            item.setData(Qt.UserRole, section_type)
            self.available_sections_list.addItem(item)

    def populate_available_components(self):
        """Poblar la lista de tipos de componentes disponibles"""
        for component_type, info in self.component_types.items():
            item = QListWidgetItem(f"{info['display_name']} - {info['description']}")
            item.setData(Qt.UserRole, component_type)
            self.available_components_list.addItem(item)

    def connect_signals(self):
        """Conectar signals"""
        # Signals de secciones
        self.add_section_button.clicked.connect(self.add_section)
        self.delete_section_button.clicked.connect(self.delete_section)
        self.move_up_button.clicked.connect(self.move_section_up)
        self.move_down_button.clicked.connect(self.move_section_down)
        self.active_sections_list.itemSelectionChanged.connect(self.on_section_selection_changed)
        self.active_sections_list.itemDoubleClicked.connect(self.edit_section_name)

        # Signals de componentes
        self.available_components_list.itemDoubleClicked.connect(self.toggle_component)
        self.active_components_list.itemDoubleClicked.connect(self.toggle_component_from_active_list)
        self.active_components_list.itemSelectionChanged.connect(self.on_component_selection_changed)
        self.toggle_component_button.clicked.connect(self.toggle_selected_component)
        self.delete_component_button.clicked.connect(self.delete_component)

        self.update_header_sections()

    def add_section(self):
        """Agregar una nueva sección"""
        current_item = self.available_sections_list.currentItem()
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
            section_name = section_info["display_name"]
        else:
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
        self.enforce_fixed_positions()  # NUEVO: Forzar posiciones
        self.update_active_sections_list()
        self.create_section_tab(new_section)

        # Emitir signal
        self.section_created.emit(section_name, section_type)
        self.update_header_sections()

    def enforce_fixed_positions(self):
        """Forzar que Header esté siempre arriba y Footer siempre abajo"""
        header_section = None
        footer_section = None
        other_sections = []

        # Separar secciones
        for section in self.active_sections:
            if section.section_type == "header":
                header_section = section
            elif section.section_type == "footer":
                footer_section = section
            else:
                other_sections.append(section)

        # Reordenar: Header -> Otras -> Footer
        new_order = []
        if header_section:
            new_order.append(header_section)
        new_order.extend(other_sections)
        if footer_section:
            new_order.append(footer_section)

        self.active_sections = new_order

    def delete_section(self):
        """Eliminar la sección seleccionada"""
        current_row = self.active_sections_list.currentRow()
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
            self.update_active_sections_list()

            # Emitir signal
            self.section_deleted.emit(section.name)

    def move_section_up(self):
        """Mover sección hacia arriba (con validaciones)"""
        current_row = self.active_sections_list.currentRow()
        if current_row <= 0:
            return

        section = self.active_sections[current_row]
        target_section = self.active_sections[current_row - 1]

        # Validar movimientos prohibidos
        if self.is_move_forbidden(section, target_section, "up"):
            return

        # Intercambiar posiciones
        self.active_sections[current_row], self.active_sections[current_row - 1] = \
            self.active_sections[current_row - 1], self.active_sections[current_row]

        self.update_active_sections_list()
        self.active_sections_list.setCurrentRow(current_row - 1)

        # Emitir signal de reordenamiento
        section_names = [s.name for s in self.active_sections]
        self.sections_reordered.emit(section_names)
        self.update_header_sections()

    def move_section_down(self):
        """Mover sección hacia abajo (con validaciones)"""
        current_row = self.active_sections_list.currentRow()
        if current_row < 0 or current_row >= len(self.active_sections) - 1:
            return

        section = self.active_sections[current_row]
        target_section = self.active_sections[current_row + 1]

        # Validar movimientos prohibidos
        if self.is_move_forbidden(section, target_section, "down"):
            return

        # Intercambiar posiciones
        self.active_sections[current_row], self.active_sections[current_row + 1] = \
            self.active_sections[current_row + 1], self.active_sections[current_row]

        self.update_active_sections_list()
        self.active_sections_list.setCurrentRow(current_row + 1)

        # Emitir signal de reordenamiento
        section_names = [s.name for s in self.active_sections]
        self.sections_reordered.emit(section_names)
        self.update_header_sections()

    def is_move_forbidden(self, section, target_section, direction):
        """Verificar si un movimiento está prohibido"""
        section_info = self.section_types[section.section_type]
        target_info = self.section_types[target_section.section_type]

        # Header no puede moverse hacia abajo
        if section.section_type == "header" and direction == "down":
            QMessageBox.information(self, "Posición fija", "El Header debe permanecer en la parte superior.")
            return True

        # Footer no puede moverse hacia arriba
        if section.section_type == "footer" and direction == "up":
            QMessageBox.information(self, "Posición fija", "El Footer debe permanecer en la parte inferior.")
            return True

        # Nada puede moverse por encima del Header
        if target_section.section_type == "header" and direction == "up":
            QMessageBox.information(self, "Posición fija", "No se puede mover nada por encima del Header.")
            return True

        # Nada puede moverse por debajo del Footer
        if target_section.section_type == "footer" and direction == "down":
            QMessageBox.information(self, "Posición fija", "No se puede mover nada por debajo del Footer.")
            return True

        return False

    def toggle_component(self, item):
        """Activar/desactivar un componente"""
        component_type = item.data(Qt.UserRole)

        if not component_type:
            return

        component_info = self.component_types[component_type]

        # Buscar si ya existe
        existing_component = None
        for comp in self.active_components:
            if comp.component_type == component_type:
                existing_component = comp
                break

        if existing_component:
            # Alternar estado
            existing_component.enabled = not existing_component.enabled
            if existing_component.enabled:
                self.component_enabled.emit(existing_component.name, component_type)
            else:
                self.component_disabled.emit(existing_component.name)
        else:
            # Crear nuevo componente
            new_component = ComponentItem(
                component_type=component_type,
                name=component_info["display_name"],
                is_unique=component_info["unique"]
            )
            new_component.enabled = True
            self.active_components.append(new_component)
            self.create_component_tab(new_component)
            self.component_enabled.emit(new_component.name, component_type)

        self.update_active_components_list()

    def toggle_component_from_active_list(self, item):
        """Activar/desactivar componente desde la lista activa"""
        # Extraer el nombre del componente (sin el estado)
        component_name = item.text().split(" [")[0]

        # Buscar el componente
        for comp in self.active_components:
            if comp.name == component_name:
                comp.enabled = not comp.enabled
                if comp.enabled:
                    self.component_enabled.emit(comp.name, comp.component_type)
                else:
                    self.component_disabled.emit(comp.name)
                break

        self.update_active_components_list()

    def toggle_selected_component(self):
        """Activar/desactivar el componente seleccionado"""
        current_row = self.active_components_list.currentRow()
        if current_row < 0:
            return

        component = self.active_components[current_row]
        component.enabled = not component.enabled

        if component.enabled:
            self.component_enabled.emit(component.name, component.component_type)
        else:
            self.component_disabled.emit(component.name)

        self.update_active_components_list()

    def delete_component(self):
        """Eliminar completamente el componente seleccionado"""
        current_row = self.active_components_list.currentRow()
        if current_row < 0:
            return

        component = self.active_components[current_row]

        # Confirmar eliminación
        reply = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Estás seguro de que quieres eliminar el componente '{component.name}'?\n\nEsto eliminará toda su configuración.",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            # Emitir signal de desactivación si estaba activo
            if component.enabled:
                self.component_disabled.emit(component.name)

            # Eliminar tab dinámico
            self.remove_component_tab(component.name)

            # Eliminar de la lista
            self.active_components.pop(current_row)
            self.update_active_components_list()

            print(f"🗑️ Componente '{component.name}' eliminado completamente")

    def on_component_selection_changed(self):
        """Manejar cambio de selección en lista de componentes"""
        current_row = self.active_components_list.currentRow()
        has_selection = current_row >= 0

        self.toggle_component_button.setEnabled(has_selection)
        self.delete_component_button.setEnabled(has_selection)

        # Actualizar texto del botón según el estado
        if has_selection:
            component = self.active_components[current_row]
            if component.enabled:
                self.toggle_component_button.setText("❌ Desactivar")
            else:
                self.toggle_component_button.setText("✅ Activar")
        else:
            self.toggle_component_button.setText("🔄 Activar/Desactivar")

    def update_active_sections_list(self):
        """Actualizar la lista de secciones activas"""
        self.active_sections_list.clear()

        for section in self.active_sections:
            display_text = f"{section.name}"
            if not section.is_unique:
                display_text += f" ({self.section_types[section.section_type]['display_name']})"

            if section.fixed_position:
                display_text += " [Fija]"

            item = QListWidgetItem(display_text)
            item.setData(Qt.UserRole, section)
            self.active_sections_list.addItem(item)

    def update_active_components_list(self):
        """Actualizar la lista de componentes activos"""
        self.active_components_list.clear()

        for component in self.active_components:
            status = "✅ Activo" if component.enabled else "❌ Inactivo"
            display_text = f"{component.name} [{status}]"

            item = QListWidgetItem(display_text)
            item.setData(Qt.UserRole, component)
            self.active_components_list.addItem(item)

    def on_section_selection_changed(self):
        """Manejar cambio de selección en lista de secciones"""
        current_row = self.active_sections_list.currentRow()
        has_selection = current_row >= 0

        self.delete_section_button.setEnabled(has_selection)

        if has_selection:
            section = self.active_sections[current_row]
            can_move = not section.fixed_position

            self.move_up_button.setEnabled(can_move and current_row > 0)
            self.move_down_button.setEnabled(can_move and current_row < len(self.active_sections) - 1)
        else:
            self.move_up_button.setEnabled(False)
            self.move_down_button.setEnabled(False)

    def edit_section_name(self, item):
        """Editar nombre de sección"""
        section = item.data(Qt.UserRole)
        if section.is_unique:
            QMessageBox.information(self, "Sección única", "No se puede cambiar el nombre de secciones únicas.")
            return

        new_name, ok = QInputDialog.getText(
            self,
            "Editar nombre",
            "Nuevo nombre para la sección:",
            text=section.name
        )

        if ok and new_name.strip() and new_name.strip() != section.name:
            # Verificar duplicados
            for s in self.active_sections:
                if s.name == new_name.strip() and s != section:
                    QMessageBox.warning(self, "Nombre duplicado", "Ya existe una sección con ese nombre.")
                    return

            old_name = section.name
            section.name = new_name.strip()
            self.update_active_sections_list()

            # Actualizar tab si existe
            if old_name in self.dynamic_tabs:
                tab_info = self.dynamic_tabs[old_name]
                if self.tabs_widget:
                    self.tabs_widget.setTabText(tab_info["index"], f"📄 {section.name}")
                # Actualizar clave en diccionario
                self.dynamic_tabs[section.name] = self.dynamic_tabs.pop(old_name)

    def create_section_tab(self, section):
        """Crear tab dinámico para una sección"""
        if not self.tabs_widget:
            return

        # Crear widget específico según el tipo de sección
        if section.section_type == "header":
            tab_widget = HeaderConfigPanel(
                active_cdns=getattr(self.parent(), 'active_cdns', {}),
                active_sections=self.active_sections
            )
            tab_widget.config_changed.connect(self.on_header_config_changed)
            tab_widget.color_changed.connect(self.on_section_color_changed)
        elif section.section_type == "hero":
            tab_widget = HeroConfigPanel(
                active_cdns=getattr(self.parent(), 'active_cdns', {})
            )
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
            # Widget genérico para nuevas secciones (pendientes de implementar)
            tab_widget = QWidget()
            tab_layout = QVBoxLayout(tab_widget)
            placeholder = QLabel(f"Configuración de '{section.name}'\n\n(Próximamente)")
            placeholder.setAlignment(Qt.AlignCenter)
            placeholder.setStyleSheet("color: #666; font-size: 14px;")
            tab_layout.addWidget(placeholder)

        # Definir iconos para cada tipo de sección
        section_icons = {
            "header": "🏠",
            "hero": "🎯",
            "cards": "🃏",
            "timeline": "⏱️",
            "gallery": "🖼️",
            "footer": "🦶",
            "sidebar_left": "◀️",
            "sidebar_right": "▶️",
            "testimonials": "💬",
            "pricing": "💰",
            "features": "⭐",
            "before_after": "🔄",
            "newsletter": "📧",
            "social_feed": "📱",
            "stats": "📊",
            "team": "👥",
            "contact": "📞",
            "faq": "❓"
        }

        # Obtener icono para el tipo de sección
        icon = section_icons.get(section.section_type, "📄")
        tab_title = f"{icon} {section.name}"

        tab_index = self.tabs_widget.addTab(tab_widget, tab_title)

        # Guardar referencia
        self.dynamic_tabs[section.name] = {
            "widget": tab_widget,
            "index": tab_index
        }

    def create_component_tab(self, component):
        """Crear tab dinámico para un componente"""
        if not self.tabs_widget:
            return

        # Widget genérico para componentes (pendientes de implementar)
        tab_widget = QWidget()
        tab_layout = QVBoxLayout(tab_widget)

        # Título del componente
        title = QLabel(f"Configuración de {component.name}")
        title.setStyleSheet("font-size: 14px; font-weight: bold; margin-bottom: 10px;")
        tab_layout.addWidget(title)

        # Estado actual
        status_label = QLabel("✅ Componente Activo" if component.enabled else "❌ Componente Inactivo")
        status_label.setStyleSheet("color: #28a745;" if component.enabled else "color: #dc3545;")
        tab_layout.addWidget(status_label)

        # Placeholder de configuración
        placeholder = QLabel(f"Panel de configuración para '{component.name}'\n\n(Próximamente)")
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet("color: #666; font-size: 14px; margin-top: 20px;")
        tab_layout.addWidget(placeholder)

        # Definir iconos para cada tipo de componente
        component_icons = {
            "fab": "🔴",
            "chat_widget": "💬",
            "cookie_banner": "🍪",
            "notifications": "🔔",
            "modal_system": "📱",
            "loading_overlay": "⏳",
            "back_to_top": "⬆️"
        }

        # Obtener icono para el tipo de componente
        icon = component_icons.get(component.component_type, "🔧")
        tab_title = f"{icon} {component.name}"

        tab_index = self.tabs_widget.addTab(tab_widget, tab_title)

        # Guardar referencia
        self.dynamic_tabs[component.name] = {
            "widget": tab_widget,
            "index": tab_index
        }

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

    def remove_component_tab(self, component_name):
        """Eliminar tab dinámico de un componente"""
        if component_name in self.dynamic_tabs and self.tabs_widget:
            tab_info = self.dynamic_tabs[component_name]
            self.tabs_widget.removeTab(tab_info["index"])
            del self.dynamic_tabs[component_name]

            # Actualizar índices de tabs restantes
            for name, info in self.dynamic_tabs.items():
                if info["index"] > tab_info["index"]:
                    info["index"] -= 1

    def get_next_section_name(self, section_type):
        """Obtener el siguiente nombre disponible para un tipo de sección"""
        base_name = self.section_types[section_type]["display_name"]
        existing_names = [s.name for s in self.active_sections]

        # Buscar el número más bajo disponible
        for i in range(1, len(existing_names) + 10):
            candidate_name = f"{base_name} {i}"
            if candidate_name not in existing_names:
                return candidate_name

        return f"{base_name} 1"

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

    def get_components_data(self):
        """Obtener datos de todos los componentes"""
        return [
            {
                "name": component.name,
                "type": component.component_type,
                "enabled": component.enabled,
                "config": component.config_data
            }
            for component in self.active_components
        ]

    # ===== HANDLERS DE CONFIGURACIÓN DE SECCIONES =====

    def on_header_config_changed(self, config_data):
        """Manejar cambios en la configuración del header"""
        for section in self.active_sections:
            if section.section_type == "header":
                section.config_data = config_data
                break

        if self.main_editor:
            self.main_editor.update_preview()

        print("🏠 Configuración del header actualizada")

    def on_hero_config_changed(self, config_data):
        """Manejar cambios en configuración del hero"""
        for section in self.active_sections:
            if section.section_type == "hero":
                section.config_data = config_data
                break

        if self.main_editor:
            self.main_editor.update_preview()

        print("🎯 Configuración del hero actualizada")

    def on_cards_config_changed(self, config_data):
        """Manejar cambios en configuración de cards"""
        for section in self.active_sections:
            if section.section_type == "cards":
                section.config_data = config_data
                break

        if self.main_editor:
            self.main_editor.update_preview()

        print("🃏 Configuración de cards actualizada")

    def on_timeline_config_changed(self, config_data):
        """Manejar cambios en configuración del timeline"""
        for section in self.active_sections:
            if section.section_type == "timeline":
                section.config_data = config_data
                break

        if self.main_editor:
            self.main_editor.update_preview()

        print("⏱️ Configuración del timeline actualizada")

    def on_footer_config_changed(self, config_data):
        """Manejar cambios en la configuración del footer"""
        for section in self.active_sections:
            if section.section_type == "footer":
                section.config_data = config_data
                break

        if self.main_editor:
            self.main_editor.update_preview()

        print("🦶 Configuración del footer actualizada")

    def on_section_color_changed(self, section_type, color_key, color_value):
        """Manejar cambios de color en secciones"""
        # Este método será usado para sincronización de colores entre secciones
        pass

    def update_header_sections(self):
        """Actualizar secciones en todos los headers activos"""
        for section_name, tab_info in self.dynamic_tabs.items():
            widget = tab_info["widget"]
            if hasattr(widget, 'update_sections'):  # Solo si el widget tiene este método
                widget.update_sections(self.active_sections)
