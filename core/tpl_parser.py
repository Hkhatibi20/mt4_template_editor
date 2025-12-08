"""
Parser for MT4 template (.tpl) files.
Converts .tpl file format into Python Template objects.
"""

import re
from typing import Optional
from .template_model import Template, Window, Indicator, Expert, GraphicalObject
from .encoding_helper import read_file_with_encoding


class TPLParser:
    """Parser for MT4 template files"""
    
    def __init__(self):
        self.lines = []
        self.current_line = 0
    
    def parse_file(self, filepath: str) -> tuple:
        """
        Parse a .tpl file and return Template object with encoding.
        
        Args:
            filepath: Path to the .tpl file
            
        Returns:
            tuple: (Template object, encoding used)
        """
        # Read file with encoding detection
        content, encoding = read_file_with_encoding(filepath)
        
        # Split into lines
        self.lines = content.split('\n')
        self.current_line = 0
        
        # Create template
        template = Template()
        
        # Parse the file
        self._parse_template(template)
        
        return template, encoding
    
    def _parse_template(self, template: Template):
        """Parse the entire template"""
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line].strip()
            
            if line == '<chart>':
                self.current_line += 1
                self._parse_chart(template)
            else:
                self.current_line += 1
    
    def _parse_chart(self, template: Template):
        """Parse chart section"""
        window_counter = 0  # Track window number based on order
        
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line].strip()
            
            if line == '</chart>':
                self.current_line += 1
                return
            elif line == '<window>':
                self.current_line += 1
                window = self._parse_window(window_counter)
                if window:
                    template.add_window(window)
                    window_counter += 1  # Increment for next window
            elif line == '<expert>':
                self.current_line += 1
                expert = self._parse_expert()
                if expert:
                    template.add_expert(expert)
            elif '=' in line:
                # Chart property
                key, value = self._parse_key_value(line)
                if key:
                    template.chart_properties[key] = value
                self.current_line += 1
            else:
                self.current_line += 1
    
    def _parse_window(self, window_num: int) -> Optional[Window]:
        """Parse window section"""
        window = Window()
        window.window_num = window_num  # Set from parameter (based on order in file)
        
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line].strip()
            
            if line == '</window>':
                self.current_line += 1
                return window
            elif line == '<indicator>':
                self.current_line += 1
                indicator = self._parse_indicator()
                if indicator:
                    window.add_indicator(indicator)
            elif '=' in line:
                # Window property
                key, value = self._parse_key_value(line)
                if key == 'height':
                    try:
                        window.height = int(value)
                    except ValueError:
                        window.height = 100
                elif key == 'fixed_height':
                    try:
                        window.fixed_height = int(value)
                    except ValueError:
                        window.fixed_height = 0
                else:
                    # Store other properties (ignore window_num if present)
                    if key != 'window_num':
                        window.properties[key] = value
                self.current_line += 1
            else:
                self.current_line += 1
        
        return window
    
    def _parse_indicator(self) -> Optional[Indicator]:
        """Parse indicator section"""
        indicator = None
        
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line].strip()
            
            if line == '</indicator>':
                self.current_line += 1
                return indicator
            elif line.startswith('name='):
                # This is the indicator name
                key, value = self._parse_key_value(line)
                indicator = Indicator(value)
                self.current_line += 1
            elif line == '<expert>':
                if indicator:
                    self.current_line += 1
                    expert = self._parse_expert()
                    if expert:
                        indicator.expert = expert
                else:
                    self.current_line += 1
            elif line == '<object>':
                if indicator:
                    self.current_line += 1
                    obj = self._parse_object()
                    if obj:
                        indicator.add_object(obj)
                else:
                    self.current_line += 1
            elif '=' in line and indicator:
                # Indicator property
                key, value = self._parse_key_value(line)
                if key:
                    indicator.properties[key] = value
                self.current_line += 1
            else:
                self.current_line += 1
        
        return indicator
    
    def _parse_expert(self) -> Optional[Expert]:
        """Parse expert section (EA or indicator settings)"""
        expert = None
        in_inputs = False
        
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line].strip()
            
            if line == '</expert>':
                self.current_line += 1
                return expert
            elif line == '<inputs>':
                in_inputs = True
                self.current_line += 1
            elif line == '</inputs>':
                in_inputs = False
                self.current_line += 1
            elif line.startswith('name='):
                # Expert name
                key, value = self._parse_key_value(line)
                expert = Expert(value)
                self.current_line += 1
            elif '=' in line and expert:
                key, value = self._parse_key_value(line)
                if in_inputs:
                    # Input parameter
                    expert.inputs[key] = value
                else:
                    # Other property
                    if key == 'flags':
                        try:
                            expert.flags = int(value)
                        except ValueError:
                            expert.properties[key] = value
                    elif key == 'window_num':
                        try:
                            expert.window_num = int(value)
                        except ValueError:
                            expert.properties[key] = value
                    else:
                        expert.properties[key] = value
                self.current_line += 1
            else:
                self.current_line += 1
        
        return expert
    
    def _parse_object(self) -> Optional[GraphicalObject]:
        """Parse object section"""
        obj_type = None
        obj_name = None
        properties = {}
        
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line].strip()
            
            if line == '</object>':
                self.current_line += 1
                if obj_type is not None and obj_name:
                    return GraphicalObject(obj_type, obj_name, properties)
                return None
            elif '=' in line:
                key, value = self._parse_key_value(line)
                if key == 'type':
                    try:
                        obj_type = int(value)
                    except ValueError:
                        obj_type = 0
                elif key == 'object_name':
                    obj_name = value
                else:
                    properties[key] = value
                self.current_line += 1
            else:
                self.current_line += 1
        
        return None
    
    def _parse_key_value(self, line: str) -> tuple:
        """
        Parse a key=value line.
        
        Args:
            line: Line containing key=value
            
        Returns:
            tuple: (key, value) or (None, None) if invalid
        """
        if '=' not in line:
            return None, None
        
        # Split only on first =
        parts = line.split('=', 1)
        if len(parts) != 2:
            return None, None
        
        key = parts[0].strip()
        value = parts[1].strip()
        
        return key, value


def parse_tpl_file(filepath: str) -> tuple:
    """
    Convenience function to parse a .tpl file.
    
    Args:
        filepath: Path to the .tpl file
        
    Returns:
        tuple: (Template object, encoding used)
    """
    parser = TPLParser()
    return parser.parse_file(filepath)
