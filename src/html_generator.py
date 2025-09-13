import json

class HTMLGenerator:
    """Generador HTML dinámico para secciones configurables"""
    
    def __init__(self):
        self.load_templates()
    
    def load_templates(self):
        """Cargar templates desde JSONs"""
        try:
            with open('css_templates.json', 'r', encoding='utf-8') as f:
                self.css_data = json.load(f)
            with open('section_templates.json', 'r', encoding='utf-8') as f:
                self.templates = json.load(f)
        except FileNotFoundError as e:
            print(f"Error: No se encontró el archivo {e.filename}")
            self.css_data = {"variables": {}, "base_styles": [], "components": {}}
            self.templates = {"section_templates": {}, "item_templates": {}}
    
    def generate_html(self, general_config, sections_data, active_cdns):
        """
        Generar HTML completo
        
        Args:
            general_config: Datos de GeneralConfigPanel.get_config_data()
            sections_data: Lista de secciones activas del SectionsManager
            active_cdns: CDNs activos
        """
        # Generar head
        head_html = self.generate_head(general_config, active_cdns)
        
        # Generar body con secciones dinámicas
        body_sections = []
        
        for section in sections_data:
            section_html = self.generate_section(
                section_type=section['type'], 
                section_name=section['name'],
                section_config=section.get('config', {})
            )
            if section_html:
                body_sections.append(section_html)
        
        # Scripts personalizados
        custom_scripts = general_config.get("scripts", {})
        head_scripts = custom_scripts.get("head", "")
        body_scripts = custom_scripts.get("body", "")
        
        lang = general_config.get("general", {}).get("lang", "es")
        
        html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
    {head_html}
    {head_scripts}
</head>
<body>
    {"".join(body_sections)}
    {self.get_js_scripts(active_cdns)}
    <script>{self.templates.get('javascript', '')}</script>
    {body_scripts}
</body>
</html>"""
        return html
    
    def generate_head(self, general_config, active_cdns):
        """Generar sección head"""
        general = general_config.get("general", {})
        meta = general_config.get("meta", {})
        og = general_config.get("og", {})
        twitter = general_config.get("twitter", {})
        colors = general_config.get("colors", {})
        
        title = general.get("title", "Mi Sitio Web")
        description = general.get("description", "")
        charset = general.get("charset", "UTF-8")
        favicon = general.get("favicon", "")
        
        # Meta tags básicos
        meta_tags = []
        if meta.get("keywords"):
            meta_tags.append(f'<meta name="keywords" content="{meta["keywords"]}">')
        if meta.get("author"):
            meta_tags.append(f'<meta name="author" content="{meta["author"]}">')
        if meta.get("canonical_url"):
            meta_tags.append(f'<link rel="canonical" href="{meta["canonical_url"]}">')
        if meta.get("robots"):
            meta_tags.append(f'<meta name="robots" content="{meta["robots"]}">')
        
        # Open Graph
        og_tags = []
        if og.get("title"):
            og_tags.append(f'<meta property="og:title" content="{og["title"]}">')
        if og.get("description"):
            og_tags.append(f'<meta property="og:description" content="{og["description"]}">')
        if og.get("image"):
            og_tags.append(f'<meta property="og:image" content="{og["image"]}">')
        if og.get("type"):
            og_tags.append(f'<meta property="og:type" content="{og["type"]}">')
        
        # Twitter Cards
        twitter_tags = []
        if twitter.get("card"):
            twitter_tags.append(f'<meta name="twitter:card" content="{twitter["card"]}">')
        if twitter.get("site"):
            twitter_tags.append(f'<meta name="twitter:site" content="{twitter["site"]}">')
        if twitter.get("creator"):
            twitter_tags.append(f'<meta name="twitter:creator" content="{twitter["creator"]}">')
        
        favicon_tag = f'<link rel="icon" href="{favicon}">' if favicon else ""
        
        head_html = f"""<meta charset="{charset}">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{description}">
    {chr(10).join("    " + tag for tag in meta_tags)}
    {chr(10).join("    " + tag for tag in og_tags)}
    {chr(10).join("    " + tag for tag in twitter_tags)}
    {favicon_tag}
    {self.get_css_links(active_cdns)}
    {self.generate_css(colors)}"""
        
        return head_html
    
    def generate_css(self, colors):
        """Generar CSS dinámico"""
        css_content = "<style>\n"
        
        # Variables CSS con colores personalizados
        variables = self.css_data.get("variables", {}).copy()
        variables.update(colors)  # Sobrescribir con colores del usuario
        
        # Generar CSS variables
        css_vars = []
        for key, value in variables.items():
            css_key = key.replace("_", "-")
            css_vars.append(f"--{css_key}: {value}")
        
        css_content += ":root {\n    " + ";\n    ".join(css_vars) + ";\n}\n"
        
        # Base styles
        for style in self.css_data.get("base_styles", []):
            css_content += style + "\n"
        
        # Component styles
        for component_styles in self.css_data.get("components", {}).values():
            for style in component_styles:
                css_content += style + "\n"
        
        css_content += "</style>"
        return css_content
    
    def get_css_links(self, active_cdns):
        """Generar links CSS de CDNs"""
        links = []
        for cdn_key, cdn_data in active_cdns.items():
            if cdn_data.get("enabled") and cdn_data.get("type") == "css":
                links.append(f'<link rel="stylesheet" href="{cdn_data["url"]}">')
        return "\n    ".join(links)
    
    def get_js_scripts(self, active_cdns):
        """Generar scripts JS de CDNs"""
        scripts = []
        for cdn_key, cdn_data in active_cdns.items():
            if cdn_data.get("enabled") and cdn_data.get("type") == "js":
                scripts.append(f'<script src="{cdn_data["url"]}"></script>')
        return "\n    ".join(scripts)
    
    def generate_section(self, section_type, section_name, section_config):
        """Generar HTML de una sección específica"""
        
        # Dispatcher a handlers específicos
        handlers = {
            "header": self.handle_header_section,
            "hero": self.handle_hero_section,
            "cards": self.handle_cards_section,
            "timeline": self.handle_timeline_section,
            "footer": self.handle_footer_section
        }
        
        handler = handlers.get(section_type)
        if not handler:
            return f"<!-- Sección {section_type} no implementada -->"
        
        return handler(section_name, section_config)
    
    def handle_header_section(self, section_name, config):
        """Handler para secciones header"""
        if not config.get("enabled"):
            return ""
        
        basic = config.get("basic", {})
        style = config.get("style", {})
        elements = config.get("elements", {})
        behavior = config.get("behavior", {})
        
        # Generar navegación dinámicamente
        nav_links = elements.get("nav_links", {})
        nav_html = []
        for link_key, link_data in nav_links.items():
            if link_data.get("enabled"):
                nav_html.append(f'<a href="#{link_key.lower().replace(" ", "-")}">{link_data.get("text", link_key)}</a>')
        navigation = "\n        ".join(nav_html)
        
        # Logo
        logo_url = basic.get("logo_url", "")
        logo_link = basic.get("logo_link", "#")
        brand_logo_html = f'<a class="brand__logo" href="{logo_link}"><img src="{logo_url}" alt="Logo"></a>' if logo_url else '<div class="brand__logo"></div>'
        
        # Estilos personalizados
        header_styles = []
        if style.get("background_color"):
            header_styles.append(f"background-color: {style['background_color']}")
        if style.get("opacity"):
            header_styles.append(f"opacity: {style['opacity']}")
        if not style.get("height_auto") and style.get("height_px"):
            header_styles.append(f"min-height: {style['height_px']}px")
        if not behavior.get("sticky"):
            header_styles.append("position: relative")
        
        header_custom_styles = "; ".join(header_styles)
        
        # Fuente del título
        brand_font_style = f"font-family: {style.get('font_family', '')}" if style.get('font_family') else ""
        
        # Información de contacto
        contact_info = elements.get("contact_info", {})
        contact_html = []
        if contact_info.get("phone"):
            contact_html.append(f'<a href="tel:{contact_info["phone"]}" title="Llamar">📞 {contact_info["phone"]}</a>')
        if contact_info.get("email"):
            contact_html.append(f'<a href="mailto:{contact_info["email"]}" title="Enviar email">✉️ {contact_info["email"]}</a>')
        contact_info_html = f'<div class="header-contact">{"".join(contact_html)}</div>' if contact_html else ""
        
        # Redes sociales
        social_media = elements.get("social_media", {})
        social_html = []
        social_icons = {
            "facebook": "🔗", "twitter": "🐦", "instagram": "📷",
            "linkedin": "💼", "youtube": "🎥", "github": "⚡"
        }
        for platform, url in social_media.items():
            if url:
                icon = social_icons.get(platform, "🔗")
                social_html.append(f'<a href="{url}" target="_blank" rel="noopener" title="{platform.title()}">{icon}</a>')
        social_links_html = f'<div class="header-social">{"".join(social_html)}</div>' if social_html else ""
        
        # Selector de idioma
        language = elements.get("language", {})
        lang_selector_html = ""
        if language.get("show_selector"):
            available_langs = language.get("available_languages", "").strip()
            if available_langs:
                lang_codes = [lang.strip() for lang in available_langs.split(",")]
                if len(lang_codes) > 1:
                    lang_names = {"es": "Español", "en": "English", "fr": "Français", "de": "Deutsch"}
                    options = [f'<option value="{code}">{lang_names.get(code, code.upper())}</option>' for code in lang_codes]
                    lang_selector_html = f'<div class="header-lang-selector"><select>{"".join(options)}</select></div>'
        
        # Botón CTA
        cta_button = elements.get("cta_button", {})
        cta_button_html = ""
        if cta_button.get("text") and cta_button.get("link"):
            style_class = f"btn btn--{cta_button.get('style', 'primary')}"
            cta_button_html = f'<div class="header-cta"><a class="{style_class}" href="{cta_button["link"]}">{cta_button["text"]}</a></div>'
        
        # Usar template
        template = self.templates.get("section_templates", {}).get("header", {}).get("template", "")
        if not template:
            return "<!-- Template header no encontrado -->"
        
        return template.format(
            title=basic.get("brand_title", ""),
            navigation=navigation,
            brand_logo_html=brand_logo_html,
            header_custom_styles=header_custom_styles,
            brand_font_style=brand_font_style,
            entrance_animation=behavior.get("animation", {}).get("type", "none"),
            scroll_behavior=behavior.get("scroll_behavior", {}).get("type", "normal"),
            scroll_threshold=behavior.get("scroll_behavior", {}).get("threshold", "100"),
            contact_info_html=contact_info_html,
            social_links_html=social_links_html,
            lang_selector_html=lang_selector_html,
            cta_button_html=cta_button_html
        )
    
    def handle_hero_section(self, section_name, config):
        """Handler para secciones hero"""
        if not config.get("enabled"):
            return ""
        
        basic = config.get("basic", {})
        slides = config.get("slides", [])
        
        if not slides:
            return "<!-- Hero sin slides -->"
        
        # Procesar slides
        processed_slides = []
        for slide_data in slides:
            slide_info = slide_data.get("data", {})
            
            # Eyebrows con rainbow
            eyebrows_text = slide_info.get("content", {}).get("eyebrows", "")
            eyebrow_html = self.process_eyebrows(eyebrows_text, basic.get("eyebrow_rainbow", False))
            
            # Background
            background = slide_info.get("background", {})
            hero_bg_style = self.process_hero_background(background)
            
            # Botones
            buttons = slide_info.get("buttons", [])
            buttons_html = self.process_hero_buttons(buttons)
            
            # Fuentes
            hero_fonts = f"--hero-title-font: {basic.get('title_font', 'inherit')}; --hero-body-font: {basic.get('text_font', 'inherit')}"
            
            processed_slides.append({
                "eyebrow_html": eyebrow_html,
                "title": slide_info.get("content", {}).get("title", ""),
                "text": slide_info.get("content", {}).get("text", ""),
                "buttons_html": buttons_html,
                "hero_bg_style": hero_bg_style,
                "hero_fonts": hero_fonts
            })
        
        # Single slide vs carousel
        if len(processed_slides) == 1:
            slide = processed_slides[0]
            template = self.templates.get("section_templates", {}).get("hero_single", {}).get("template", "")
            if not template:
                return "<!-- Template hero_single no encontrado -->"
            return template.format(**slide)
        else:
            # Carousel
            slides_html = []
            for slide in processed_slides:
                slide_template = self.templates.get("item_templates", {}).get("hero_slide", {}).get("template", "")
                if slide_template:
                    slides_html.append(slide_template.format(**slide))
            
            dots_html = "".join([f'<button class="dot" onclick="showSlide({i})"></button>' for i in range(len(processed_slides))])
            
            template = self.templates.get("section_templates", {}).get("hero_carousel", {}).get("template", "")
            if not template:
                return "<!-- Template hero_carousel no encontrado -->"
            
            return template.format(
                slides_html="\n            ".join(slides_html),
                dots_html=dots_html
            )
    
    def handle_cards_section(self, section_name, config):
        """Handler para secciones cards"""
        if not config.get("enabled"):
            return ""
        
        basic = config.get("basic", {})
        cards = config.get("cards", [])
        
        # Section header
        section_header = basic.get("section_header", {})
        eyebrow = section_header.get("eyebrow", "")
        title = section_header.get("title", "")
        description = section_header.get("description", "")
        
        # Procesar eyebrow con rainbow
        if basic.get("eyebrow_rainbow"):
            eyebrow = f'<span class="rainbow-eyebrow">{eyebrow}</span>'
        
        # Grid columns
        grid_columns = basic.get("grid_columns", 3)
        grid_class = f"grid-{grid_columns}"
        
        # Procesar cards
        cards_html = []
        for card_data in cards:
            card_info = card_data.get("data", {})
            card_type = card_data.get("type", "basic")
            
            card_html = self.process_card(card_info, card_type)
            if card_html:
                cards_html.append(card_html)
        
        # Usar template genérico de cards
        template = self.templates.get("section_templates", {}).get("section_with_cards", {}).get("template", "")
        if not template:
            return "<!-- Template section_with_cards no encontrado -->"
        
        return template.format(
            section_id=section_name.lower().replace(" ", "-"),
            section_class="container",
            eyebrow=eyebrow,
            title=title,
            description=description,
            cards="\n            ".join(cards_html),
            grid_class=grid_class
        )
        
    def handle_timeline_section(self, section_name, config):
        """Handler para secciones timeline"""
        if not config.get("enabled"):
            return ""
        
        basic = config.get("basic", {})
        items = config.get("items", [])
        
        # Section header
        section_header = basic.get("section_header", {})
        eyebrow = section_header.get("eyebrow", "")
        title = section_header.get("title", "")
        description = section_header.get("description", "")
        
        # Procesar eyebrow con rainbow
        if basic.get("eyebrow_rainbow"):
            eyebrow = f'<span class="rainbow-eyebrow">{eyebrow}</span>'
        
        # Procesar items del timeline
        timeline_items_html = []
        for item_data in items:
            item_info = item_data.get("data", {})
            item_html = self.process_timeline_item(item_info)
            if item_html:
                timeline_items_html.append(item_html)
        
        # Usar template
        template = self.templates.get("section_templates", {}).get("section_with_timeline", {}).get("template", "")
        if not template:
            return "<!-- Template section_with_timeline no encontrado -->"
        
        return template.format(
            section_id=section_name.lower().replace(" ", "-"),
            eyebrow=eyebrow,
            title=title,
            description=description,
            timeline_items="\n        ".join(timeline_items_html)
        )
    
    def handle_footer_section(self, section_name, config):
        """Handler para secciones footer"""
        template = self.templates.get("section_templates", {}).get("footer", {}).get("template", "")
        if not template:
            return "<!-- Template footer no encontrado -->"
        return template
    
    # Métodos helper
    
    def process_eyebrows(self, text, rainbow=False):
        """Procesar eyebrows con opción rainbow"""
        if not text:
            return ""
        
        parts = [p.strip() for p in text.split(",") if p.strip()]
        if not parts:
            return ""
        
        if rainbow and len(parts) > 1:
            spans = []
            colors = ["#ff6b6b", "#4ecdc4", "#45b7d1", "#96ceb4", "#feca57", "#ff9ff3"]
            for i, part in enumerate(parts):
                color = colors[i % len(colors)]
                spans.append(f'<span class="hero__eyebrow" style="background-color: {color};">{part}</span>')
            return "".join(spans)
        else:
            return "".join([f'<span class="hero__eyebrow">{part}</span>' for part in parts])
    
    def process_hero_background(self, background):
        """Procesar background del hero"""
        bg_type = background.get("type", "color")
        
        if bg_type == "image" and background.get("image_url"):
            overlay = ""
            if background.get("overlay_enabled"):
                opacity = background.get("overlay_opacity", 0.5)
                overlay = f", rgba(0,0,0,{opacity})"
            return f'background: linear-gradient(rgba(0,0,0,0.1){overlay}), url("{background["image_url"]}") center/cover no-repeat;'
        elif bg_type == "gradient":
            color1 = background.get("color_primary", "#007bff")
            color2 = background.get("color_secondary", "#0056b3")
            return f'background: linear-gradient(135deg, {color1}, {color2});'
        else:
            color = background.get("color_primary", "#007bff")
            return f'background: {color};'
    
    def process_hero_buttons(self, buttons):
        """Procesar botones del hero"""
        if not buttons:
            return ""
        
        button_html = []
        for button in buttons:
            text = button.get("text", "")
            link = button.get("link", "#")
            style = button.get("style", "primary")
            
            if text:
                css_class = f"btn btn--{style}"
                button_html.append(f'<a class="{css_class}" href="{link}">{text}</a>')
        
        return "".join(button_html)
    
    def process_card(self, card_data, card_type):
        """Procesar una card individual"""
        content = card_data.get("content", {})
        style = card_data.get("style", {})
        actions = card_data.get("actions", {})
        
        # Template según tipo
        template_name = f"card_{card_type}"
        template = self.templates.get("item_templates", {}).get(template_name, {}).get("template", "")
        
        if not template:
            # Fallback a card básica
            template = self.templates.get("item_templates", {}).get("card_basic", {}).get("template", "")
        
        if not template:
            return ""
        
        # Preparar datos según el tipo de card
        card_vars = {
            "icon": content.get("icon", ""),
            "title": content.get("title", "Sin título"),
            "description": content.get("description", ""),
            "text": content.get("description", ""),  # Alias
            "pill_text": content.get("pill_text", ""),
            "meta": content.get("meta", ""),
            "image_url": content.get("image_url", ""),
            "pill_color": style.get("pill_color", "#007bff"),
            "elevation": style.get("elevation", "shadow"),
            "border": style.get("border", "rounded"),
        }
        
        # Botón de acción
        button_data = actions.get("button", {})
        if button_data.get("text") and button_data.get("link"):
            button_class = f"btn btn--{button_data.get('style', 'primary')}"
            card_vars["button_html"] = f'<a class="{button_class}" href="{button_data["link"]}">{button_data["text"]}</a>'
        else:
            card_vars["button_html"] = ""
        
        # Read more link
        read_more = actions.get("read_more_link", "")
        card_vars["read_more_link"] = read_more
        
        try:
            return template.format(**card_vars)
        except KeyError as e:
            print(f"Campo faltante en card template: {e}")
            return ""

    def process_timeline_item(self, item_data):
        """Procesar un item individual del timeline"""
        content = item_data.get("content", {})
        
        # Template del item
        template = self.templates.get("item_templates", {}).get("timeline_item", {}).get("template", "")
        if not template:
            return ""
        
        # Preparar datos
        item_vars = {
            "title": content.get("title", "Sin título"),
            "description": content.get("description", ""),
            "date": content.get("date", ""),
            "icon": content.get("icon", ""),
            "link": content.get("link", "")
        }
        
        try:
            return template.format(**item_vars)
        except KeyError as e:
            print(f"Campo faltante en timeline item template: {e}")
            return ""