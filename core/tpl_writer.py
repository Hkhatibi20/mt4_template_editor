"""
Writer for MT4 template (.tpl) files.
Converts Python Template objects back into .tpl file format.
"""

from .template_model import Template, Window, Indicator, Expert, GraphicalObject
from .encoding_helper import write_file_with_encoding


class TPLWriter:
    """Writer for MT4 template files"""
    
    def __init__(self):
        self.lines = []
    
    def write_file(self, template: Template, filepath: str, encoding: str = 'utf-8'):
        """
        Write a Template object to a .tpl file.
        
        Args:
            template: Template object to write
            filepath: Path to write the .tpl file
            encoding: Encoding to use (default: utf-8)
        """
        self.lines = []
        
        # Build the content
        self._write_template(template)
        
        # Join lines and write to file
        content = '\n'.join(self.lines)
        write_file_with_encoding(filepath, content, encoding)
    
    def _write_template(self, template: Template):
        """Write the entire template"""
        self.lines.append('<chart>')
        
        # Write chart properties
        for key, value in template.chart_properties.items():
            self.lines.append(f'{key}={value}')
        
        # Write windows
        for window in template.windows:
            self._write_window(window)
        
        # Write chart-level experts
        for expert in template.experts:
            self._write_expert(expert)
        
        self.lines.append('</chart>')
        self.lines.append('')  # Empty line at end
    
    def _write_window(self, window: Window):
        """Write window section"""
        self.lines.append('')
        self.lines.append('<window>')
        self.lines.append(f'height={window.height}')
        self.lines.append(f'fixed_height={window.fixed_height}')
        
        # Write window properties
        for key, value in window.properties.items():
            self.lines.append(f'{key}={value}')
        
        # Write indicators
        for indicator in window.indicators:
            self._write_indicator(indicator)
        
        self.lines.append('</window>')
    
    def _write_indicator(self, indicator: Indicator):
        """Write indicator section"""
        self.lines.append('<indicator>')
        self.lines.append(f'name={indicator.name}')
        
        # Write indicator expert settings if present
        if indicator.expert:
            self._write_expert(indicator.expert)
        
        # Write indicator properties (draw settings, colors, etc.)
        for key, value in indicator.properties.items():
            self.lines.append(f'{key}={value}')
        
        # Write indicator objects
        for obj in indicator.objects:
            self._write_object(obj)
        
        self.lines.append('</indicator>')
    
    def _write_expert(self, expert: Expert):
        """Write expert section"""
        self.lines.append('<expert>')
        self.lines.append(f'name={expert.name}')
        
        # Write flags if present
        if expert.flags is not None:
            self.lines.append(f'flags={expert.flags}')
        
        # Write window_num if present
        if expert.window_num is not None:
            self.lines.append(f'window_num={expert.window_num}')
        
        # Write other properties
        for key, value in expert.properties.items():
            self.lines.append(f'{key}={value}')
        
        # Write inputs if present
        if expert.inputs:
            self.lines.append('<inputs>')
            for key, value in expert.inputs.items():
                self.lines.append(f'{key}={value}')
            self.lines.append('</inputs>')
        
        self.lines.append('</expert>')
    
    def _write_object(self, obj: GraphicalObject):
        """Write object section"""
        self.lines.append('<object>')
        self.lines.append(f'type={obj.type}')
        self.lines.append(f'object_name={obj.name}')
        
        # Write all object properties
        for key, value in obj.properties.items():
            self.lines.append(f'{key}={value}')
        
        self.lines.append('</object>')


def write_tpl_file(template: Template, filepath: str, encoding: str = 'utf-8'):
    """
    Convenience function to write a .tpl file.
    
    Args:
        template: Template object to write
        filepath: Path to write the .tpl file
        encoding: Encoding to use (default: utf-8)
    """
    writer = TPLWriter()
    writer.write_file(template, filepath, encoding)
