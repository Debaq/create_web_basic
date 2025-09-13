from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor
from PySide6.QtCore import QRegularExpression
import re

class HTMLHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_highlighting_rules()

    def setup_highlighting_rules(self):
        self.highlighting_rules = []

        # HTML Tags
        tag_format = QTextCharFormat()
        tag_format.setForeground(QColor("#0066CC"))  # Azul
        tag_format.setFontWeight(600)
        tag_pattern = QRegularExpression(r"<[!?/]?[a-zA-Z0-9_-]+(?:\s|>|/>)")
        self.highlighting_rules.append((tag_pattern, tag_format))

        # HTML Attributes
        attr_format = QTextCharFormat()
        attr_format.setForeground(QColor("#CC6600"))  # Naranja
        attr_pattern = QRegularExpression(r"\b[a-zA-Z0-9_-]+(?=\s*=)")
        self.highlighting_rules.append((attr_pattern, attr_format))

        # Bootstrap specific attributes
        bootstrap_attr_format = QTextCharFormat()
        bootstrap_attr_format.setForeground(QColor("#D63384"))  # Rosa Bootstrap
        bootstrap_attr_format.setFontWeight(600)
        bootstrap_attr_pattern = QRegularExpression(r"\bdata-bs-[a-zA-Z0-9_-]+(?=\s*=)")
        self.highlighting_rules.append((bootstrap_attr_pattern, bootstrap_attr_format))

        # HTML Attribute Values
        value_format = QTextCharFormat()
        value_format.setForeground(QColor("#009900"))  # Verde
        value_pattern = QRegularExpression(r'"[^"]*"')
        self.highlighting_rules.append((value_pattern, value_format))

        # Bootstrap Classes
        bootstrap_class_format = QTextCharFormat()
        bootstrap_class_format.setForeground(QColor("#6F42C1"))  # Púrpura Bootstrap
        bootstrap_class_format.setFontWeight(600)
        bootstrap_class_pattern = QRegularExpression(r'\b(container|container-fluid|row|col|col-\d+|col-sm-\d+|col-md-\d+|col-lg-\d+|col-xl-\d+|col-xxl-\d+|btn|btn-primary|btn-secondary|btn-success|btn-danger|btn-warning|btn-info|btn-light|btn-dark|card|card-body|card-header|card-footer|navbar|nav|nav-link|dropdown|modal|alert|badge|breadcrumb|pagination|progress|spinner|toast|tooltip|popover|carousel|accordion|offcanvas|d-none|d-block|d-inline|d-inline-block|d-flex|d-grid|text-center|text-left|text-right|text-start|text-end|text-nowrap|text-break|fw-bold|fw-normal|fst-italic|text-decoration-none|text-uppercase|text-lowercase|text-capitalize|bg-primary|bg-secondary|bg-success|bg-danger|bg-warning|bg-info|bg-light|bg-dark|text-primary|text-secondary|text-success|text-danger|text-warning|text-info|text-light|text-dark|text-muted|m-\d+|mt-\d+|mb-\d+|ms-\d+|me-\d+|mx-\d+|my-\d+|p-\d+|pt-\d+|pb-\d+|ps-\d+|pe-\d+|px-\d+|py-\d+|border|border-\d+|rounded|rounded-\d+|shadow|position-relative|position-absolute|position-fixed|position-sticky|top-\d+|bottom-\d+|start-\d+|end-\d+|w-\d+|h-\d+|mw-\d+|mh-\d+|vw-\d+|vh-\d+|min-vw-\d+|min-vh-\d+|flex-row|flex-column|flex-wrap|flex-nowrap|justify-content-start|justify-content-end|justify-content-center|justify-content-between|justify-content-around|justify-content-evenly|align-items-start|align-items-end|align-items-center|align-items-baseline|align-items-stretch|align-content-start|align-content-end|align-content-center|align-content-between|align-content-around|align-content-stretch|align-self-start|align-self-end|align-self-center|align-self-baseline|align-self-stretch|order-\d+|flex-fill|flex-grow-\d+|flex-shrink-\d+|gap-\d+|overflow-auto|overflow-hidden|overflow-visible|overflow-scroll|user-select-none|pe-none|pe-auto|visually-hidden|invisible|opacity-\d+|z-index-\d+)\b')
        self.highlighting_rules.append((bootstrap_class_pattern, bootstrap_class_format))

        # HTML Entities
        entity_format = QTextCharFormat()
        entity_format.setForeground(QColor("#8E44AD"))  # Púrpura oscuro
        entity_format.setFontWeight(600)
        entity_pattern = QRegularExpression(r"&[a-zA-Z0-9#]+;")
        self.highlighting_rules.append((entity_pattern, entity_format))

        # URLs and Links
        url_format = QTextCharFormat()
        url_format.setForeground(QColor("#2980B9"))  # Azul enlace
        url_format.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SingleUnderline)
        url_pattern = QRegularExpression(r"https?://[^\s<>\"']+|mailto:[^\s<>\"']+|ftp://[^\s<>\"']+")
        self.highlighting_rules.append((url_pattern, url_format))

        # JavaScript Keywords
        js_keyword_format = QTextCharFormat()
        js_keyword_format.setForeground(QColor("#0000FF"))  # Azul
        js_keyword_format.setFontWeight(600)
        js_keyword_pattern = QRegularExpression(r'\b(var|let|const|function|if|else|for|while|do|switch|case|default|break|continue|return|try|catch|finally|throw|new|this|typeof|instanceof|in|of|true|false|null|undefined|class|extends|import|export|async|await|yield|static|super|constructor)\b')
        self.highlighting_rules.append((js_keyword_pattern, js_keyword_format))

        # JavaScript Strings
        js_string_format = QTextCharFormat()
        js_string_format.setForeground(QColor("#009900"))  # Verde
        js_string_pattern = QRegularExpression(r"'[^']*'")
        self.highlighting_rules.append((js_string_pattern, js_string_format))

        # JavaScript Template Literals
        js_template_format = QTextCharFormat()
        js_template_format.setForeground(QColor("#009900"))  # Verde
        js_template_pattern = QRegularExpression(r"`[^`]*`")
        self.highlighting_rules.append((js_template_pattern, js_template_format))

        # JavaScript Template Literal Expressions
        js_template_expr_format = QTextCharFormat()
        js_template_expr_format.setForeground(QColor("#FF6600"))  # Naranja
        js_template_expr_format.setFontWeight(600)
        js_template_expr_pattern = QRegularExpression(r"\$\{[^}]*\}")
        self.highlighting_rules.append((js_template_expr_pattern, js_template_expr_format))

        # JavaScript Numbers
        js_number_format = QTextCharFormat()
        js_number_format.setForeground(QColor("#FF6600"))  # Naranja
        js_number_pattern = QRegularExpression(r"\b\d+(?:\.\d+)?\b")
        self.highlighting_rules.append((js_number_pattern, js_number_format))

        # JavaScript Comments (single line)
        js_comment_format = QTextCharFormat()
        js_comment_format.setForeground(QColor("#999999"))  # Gris
        js_comment_format.setFontItalic(True)
        js_comment_pattern = QRegularExpression(r"//.*")
        self.highlighting_rules.append((js_comment_pattern, js_comment_format))

        # JavaScript Comments (multi line)
        js_multiline_comment_format = QTextCharFormat()
        js_multiline_comment_format.setForeground(QColor("#999999"))  # Gris
        js_multiline_comment_format.setFontItalic(True)
        js_multiline_comment_pattern = QRegularExpression(r"/\*.*?\*/")
        self.highlighting_rules.append((js_multiline_comment_pattern, js_multiline_comment_format))

        # CSS Selectors
        css_selector_format = QTextCharFormat()
        css_selector_format.setForeground(QColor("#6F42C1"))  # Púrpura
        css_selector_format.setFontWeight(600)
        css_selector_pattern = QRegularExpression(r"[.#]?[a-zA-Z0-9_-]+(?=\s*\{)|[a-zA-Z0-9_-]+(?=\s*\{)")
        self.highlighting_rules.append((css_selector_pattern, css_selector_format))

        # CSS Pseudo-classes and Pseudo-elements
        css_pseudo_format = QTextCharFormat()
        css_pseudo_format.setForeground(QColor("#8E44AD"))  # Púrpura oscuro
        css_pseudo_format.setFontWeight(600)
        css_pseudo_pattern = QRegularExpression(r":+[a-zA-Z0-9_-]+(?:\([^)]*\))?")
        self.highlighting_rules.append((css_pseudo_pattern, css_pseudo_format))

        # CSS Properties
        css_property_format = QTextCharFormat()
        css_property_format.setForeground(QColor("#E74C3C"))  # Rojo
        css_property_pattern = QRegularExpression(r"[a-zA-Z-]+(?=\s*:)")
        self.highlighting_rules.append((css_property_pattern, css_property_format))

        # CSS Functions
        css_function_format = QTextCharFormat()
        css_function_format.setForeground(QColor("#9B59B6"))  # Púrpura
        css_function_format.setFontWeight(600)
        css_function_pattern = QRegularExpression(r"\b(calc|var|rgb|rgba|hsl|hsla|url|linear-gradient|radial-gradient|repeating-linear-gradient|repeating-radial-gradient|cubic-bezier|steps|attr|counter|counters|max|min|clamp|fit-content|minmax|repeat)\s*\(")
        self.highlighting_rules.append((css_function_pattern, css_function_format))

        # CSS Values
        css_value_format = QTextCharFormat()
        css_value_format.setForeground(QColor("#27AE60"))  # Verde
        css_value_pattern = QRegularExpression(r"(?<=:\s)[^;]+(?=;)")
        self.highlighting_rules.append((css_value_pattern, css_value_format))

        # CSS Units and Numbers
        css_number_format = QTextCharFormat()
        css_number_format.setForeground(QColor("#F39C12"))  # Naranja
        css_number_pattern = QRegularExpression(r"\b\d+(?:\.\d+)?(?:px|em|rem|%|vh|vw|pt|pc|in|cm|mm|ex|ch|fr|s|ms|deg|rad|turn)?\b")
        self.highlighting_rules.append((css_number_pattern, css_number_format))

        # CSS Colors (hex, rgb, rgba, hsl, hsla)
        css_color_format = QTextCharFormat()
        css_color_format.setForeground(QColor("#8E44AD"))  # Púrpura oscuro
        css_color_pattern = QRegularExpression(r"#[0-9a-fA-F]{3,6}|rgb\([^)]+\)|rgba\([^)]+\)|hsl\([^)]+\)|hsla\([^)]+\)")
        self.highlighting_rules.append((css_color_pattern, css_color_format))

        # CSS Variables
        css_var_format = QTextCharFormat()
        css_var_format.setForeground(QColor("#E67E22"))  # Naranja oscuro
        css_var_format.setFontWeight(600)
        css_var_pattern = QRegularExpression(r"--[a-zA-Z0-9_-]+")
        self.highlighting_rules.append((css_var_pattern, css_var_format))

        # Comments (HTML)
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#999999"))  # Gris claro
        comment_format.setFontItalic(True)
        comment_pattern = QRegularExpression(r"<!--.*?-->")
        self.highlighting_rules.append((comment_pattern, comment_format))

        # CSS Comments
        css_comment_format = QTextCharFormat()
        css_comment_format.setForeground(QColor("#999999"))  # Gris claro
        css_comment_format.setFontItalic(True)
        css_comment_pattern = QRegularExpression(r"/\*.*?\*/")
        self.highlighting_rules.append((css_comment_pattern, css_comment_format))

        # Doctype
        doctype_format = QTextCharFormat()
        doctype_format.setForeground(QColor("#990099"))  # Púrpura
        doctype_format.setFontWeight(600)
        doctype_pattern = QRegularExpression(r"<!DOCTYPE[^>]*>")
        self.highlighting_rules.append((doctype_pattern, doctype_format))

    def highlightBlock(self, text):
        for pattern, format in self.highlighting_rules:
            expression = pattern
            iterator = expression.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)