import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

try:
    from bs4 import BeautifulSoup
    import html5lib
    from cssbeautifier import beautify as css_beautify
    from jsbeautifier import beautify as js_beautify
    import tinycss2
    import esprima
except ImportError as e:
    print(f"Error: Falta instalar librerías - {e}")
    print("Ejecuta: pip install beautifulsoup4 html5lib cssbeautifier tinycss2 jsbeautifier esprima")


@dataclass
class ValidationError:
    """Representa un error de validación"""
    type: str  # "html", "css", "js"
    line: int
    column: int
    message: str
    severity: str  # "error", "warning"


class HTMLFormatter:
    """Formateador y validador de HTML, CSS y JavaScript"""
    
    def __init__(self):
        self.errors: List[ValidationError] = []
    
    def format_and_validate(self, html_content: str) -> Tuple[str, List[ValidationError]]:
        """
        Formatear y validar HTML completo
        
        Returns:
            Tuple[str, List[ValidationError]]: HTML formateado y lista de errores
        """
        self.errors = []
        
        try:
            # 1. Extraer y validar CSS y JS por separado
            css_blocks = self._extract_css_blocks(html_content)
            js_blocks = self._extract_js_blocks(html_content)
            
            # 2. Validar CSS
            for block_info in css_blocks:
                self._validate_css(block_info['content'], block_info['start_line'])
            
            # 3. Validar JavaScript
            for block_info in js_blocks:
                self._validate_js(block_info['content'], block_info['start_line'])
            
            # 4. Parsear y validar estructura HTML
            formatted_html = self._format_html(html_content)
            
            # 5. Validar HTML estructura
            self._validate_html_structure(formatted_html)
            
            return formatted_html, self.errors
            
        except Exception as e:
            error = ValidationError(
                type="html",
                line=1,
                column=1,
                message=f"Error crítico en el formateo: {str(e)}",
                severity="error"
            )
            self.errors.append(error)
            return html_content, self.errors
    
    def _extract_css_blocks(self, html: str) -> List[Dict]:
        """Extraer bloques CSS del HTML"""
        css_blocks = []
        lines = html.split('\n')
        
        in_style = False
        current_css = []
        start_line = 0
        
        for i, line in enumerate(lines, 1):
            if '<style' in line.lower():
                in_style = True
                start_line = i + 1
                # Verificar si el CSS empieza en la misma línea
                style_content = re.search(r'<style[^>]*>(.*?)(?=</style>|$)', line, re.IGNORECASE | re.DOTALL)
                if style_content:
                    current_css.append(style_content.group(1))
                continue
            
            if '</style>' in line.lower():
                if in_style:
                    # Agregar contenido antes del cierre
                    before_close = line.split('</style>')[0]
                    if before_close.strip():
                        current_css.append(before_close)
                    
                    css_content = '\n'.join(current_css).strip()
                    if css_content:
                        css_blocks.append({
                            'content': css_content,
                            'start_line': start_line
                        })
                    
                    current_css = []
                    in_style = False
                continue
            
            if in_style:
                current_css.append(line)
        
        return css_blocks
    
    def _extract_js_blocks(self, html: str) -> List[Dict]:
        """Extraer bloques JavaScript del HTML"""
        js_blocks = []
        lines = html.split('\n')
        
        in_script = False
        current_js = []
        start_line = 0
        
        for i, line in enumerate(lines, 1):
            if '<script' in line.lower() and 'src=' not in line.lower():
                in_script = True
                start_line = i + 1
                # Verificar si el JS empieza en la misma línea
                script_content = re.search(r'<script[^>]*>(.*?)(?=</script>|$)', line, re.IGNORECASE | re.DOTALL)
                if script_content:
                    current_js.append(script_content.group(1))
                continue
            
            if '</script>' in line.lower():
                if in_script:
                    # Agregar contenido antes del cierre
                    before_close = line.split('</script>')[0]
                    if before_close.strip():
                        current_js.append(before_close)
                    
                    js_content = '\n'.join(current_js).strip()
                    if js_content:
                        js_blocks.append({
                            'content': js_content,
                            'start_line': start_line
                        })
                    
                    current_js = []
                    in_script = False
                continue
            
            if in_script:
                current_js.append(line)
        
        return js_blocks
    
    def _validate_css(self, css_content: str, start_line: int):
        """Validar CSS usando tinycss2"""
        try:
            # Parsear CSS
            rules = tinycss2.parse_stylesheet(css_content)
            
            for rule in rules:
                if hasattr(rule, 'type') and rule.type == 'error':
                    error = ValidationError(
                        type="css",
                        line=start_line + getattr(rule, 'source_line', 1) - 1,
                        column=getattr(rule, 'source_column', 1),
                        message=f"Error CSS: {getattr(rule, 'message', 'Error desconocido')}",
                        severity="error"
                    )
                    self.errors.append(error)
                    
        except Exception as e:
            error = ValidationError(
                type="css",
                line=start_line,
                column=1,
                message=f"Error al parsear CSS: {str(e)}",
                severity="error"
            )
            self.errors.append(error)
    
    def _validate_js(self, js_content: str, start_line: int):
        """Validar JavaScript usando esprima"""
        try:
            # Intentar parsear JavaScript
            esprima.parseScript(js_content, {'loc': True})
            
        except Exception as e:
            # Extraer información del error si está disponible
            line_match = re.search(r'Line (\d+)', str(e))
            col_match = re.search(r'Column (\d+)', str(e))
            
            error_line = start_line + int(line_match.group(1)) - 1 if line_match else start_line
            error_col = int(col_match.group(1)) if col_match else 1
            
            error = ValidationError(
                type="js",
                line=error_line,
                column=error_col,
                message=f"Error JavaScript: {str(e)}",
                severity="error"
            )
            self.errors.append(error)
    
    def _format_html(self, html_content: str) -> str:
        """Formatear HTML usando BeautifulSoup"""
        try:
            # Parsear con html5lib para máxima compatibilidad
            soup = BeautifulSoup(html_content, 'html5lib')
            
            # Formatear CSS dentro de <style> tags
            for style_tag in soup.find_all('style'):
                if style_tag.string:
                    try:
                        formatted_css = css_beautify(style_tag.string)
                        style_tag.string = f"\n{formatted_css}\n    "
                    except:
                        pass  # Mantener CSS original si falla el formateo
            
            # Formatear JavaScript dentro de <script> tags
            for script_tag in soup.find_all('script'):
                if script_tag.string and not script_tag.get('src'):
                    try:
                        formatted_js = js_beautify(script_tag.string)
                        script_tag.string = f"\n{formatted_js}\n    "
                    except:
                        pass  # Mantener JS original si falla el formateo
            
            # Formatear HTML con indentación
            formatted_html = soup.prettify(formatter='html5')
            
            return formatted_html
            
        except Exception as e:
            error = ValidationError(
                type="html",
                line=1,
                column=1,
                message=f"Error al formatear HTML: {str(e)}",
                severity="warning"
            )
            self.errors.append(error)
            return html_content
    
    def _validate_html_structure(self, html_content: str):
        """Validar estructura HTML"""
        try:
            # Parsear con BeautifulSoup para detectar errores estructurales
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Verificar estructura básica
            if not soup.find('html'):
                error = ValidationError(
                    type="html",
                    line=1,
                    column=1,
                    message="Falta el elemento <html>",
                    severity="warning"
                )
                self.errors.append(error)
            
            if not soup.find('head'):
                error = ValidationError(
                    type="html",
                    line=1,
                    column=1,
                    message="Falta el elemento <head>",
                    severity="warning"
                )
                self.errors.append(error)
            
            if not soup.find('body'):
                error = ValidationError(
                    type="html",
                    line=1,
                    column=1,
                    message="Falta el elemento <body>",
                    severity="warning"
                )
                self.errors.append(error)
            
            # Verificar atributos requeridos
            html_tag = soup.find('html')
            if html_tag and not html_tag.get('lang'):
                error = ValidationError(
                    type="html",
                    line=2,  # Típicamente en línea 2
                    column=1,
                    message="Falta el atributo 'lang' en <html>",
                    severity="warning"
                )
                self.errors.append(error)
            
            # Verificar meta charset
            if not soup.find('meta', attrs={'charset': True}):
                error = ValidationError(
                    type="html",
                    line=1,
                    column=1,
                    message="Falta <meta charset> en <head>",
                    severity="warning"
                )
                self.errors.append(error)
            
        except Exception as e:
            error = ValidationError(
                type="html",
                line=1,
                column=1,
                message=f"Error en validación HTML: {str(e)}",
                severity="error"
            )
            self.errors.append(error)
    
    def get_errors_by_type(self, error_type: str) -> List[ValidationError]:
        """Obtener errores filtrados por tipo"""
        return [error for error in self.errors if error.type == error_type]
    
    def get_error_summary(self) -> Dict[str, int]:
        """Obtener resumen de errores por tipo"""
        summary = {"html": 0, "css": 0, "js": 0}
        for error in self.errors:
            summary[error.type] += 1
        return summary
    
    def has_errors(self) -> bool:
        """Verificar si hay errores críticos"""
        return any(error.severity == "error" for error in self.errors)
    
    def has_warnings(self) -> bool:
        """Verificar si hay advertencias"""
        return any(error.severity == "warning" for error in self.errors)