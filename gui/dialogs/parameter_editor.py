"""
Parameter Editor Dialog
Edit indicator and expert advisor parameters (inputs).
"""

import customtkinter as ctk
from tkinter import messagebox, colorchooser
from typing import Dict
import re


def mt4_color_to_rgb(color_int):
    """Convert MT4 color (BGR integer) to RGB tuple"""
    try:
        color_int = int(color_int)
        # MT4 uses BGR format
        b = (color_int >> 16) & 0xFF
        g = (color_int >> 8) & 0xFF
        r = color_int & 0xFF
        return (r, g, b)
    except:
        return (128, 128, 128)  # Default gray


def rgb_to_mt4_color(r, g, b):
    """Convert RGB tuple to MT4 color (BGR integer)"""
    # MT4 uses BGR format
    return r | (g << 8) | (b << 16)


def rgb_to_hex(r, g, b):
    """Convert RGB to hex color string"""
    return f'#{r:02x}{g:02x}{b:02x}'


def is_color_parameter(key: str, value: str = None) -> bool:
    """
    Check if parameter is a color based on name and/or value.
    
    Args:
        key: Parameter name
        value: Parameter value (optional)
    
    Returns:
        bool: True if this appears to be a color parameter
    """
    # Check 1: Name contains 'color'
    key_lower = key.lower()
    if 'color' in key_lower or 'clr' in key_lower:
        return True
    
    # Check 2: Value-based heuristic (if value provided)
    if value is not None:
        try:
            int_value = int(value)
            
            # MT4 color codes are typically 0-16777215 (0x00000000 to 0x00FFFFFF)
            # But we need to exclude common non-color parameters
            if 0 <= int_value <= 16777215:
                # Exclude parameters that are clearly not colors
                exclude_keywords = ['shift', 'period', 'ma_period', 'bars', 'level', 
                                   'mode', 'method', 'applied', 'price', 'deviation',
                                   'steps', 'maximum', 'minimum', 'lots', 'style',
                                   'width', 'timeframe', 'type']
                
                # If name contains any exclude keyword, probably not a color
                if any(keyword in key_lower for keyword in exclude_keywords):
                    return False
                
                # If value is very small (< 10) and not named like color, probably not a color
                if int_value < 10 and 'color' not in key_lower and 'clr' not in key_lower:
                    return False
                
                # Common color values - strong indicator
                common_colors = [0, 255, 65280, 65535, 16711680, 16776960, 16777215,
                               42495, 8421504, 32768, 128, 8388608, 16711935]
                if int_value in common_colors:
                    return True
                
                # Otherwise, if value is in reasonable color range and not excluded, maybe color
                if int_value > 100:  # Values > 100 are more likely to be colors
                    return True
                    
        except (ValueError, TypeError):
            pass
    
    return False


class ParameterEditor(ctk.CTkToplevel):
    """Dialog for editing indicator/expert parameters"""
    
    def __init__(self, parent, item_name: str, inputs: Dict[str, str], item_type: str = "Indicator", window=None):
        super().__init__(parent)
        
        self.item_name = item_name
        self.inputs = inputs.copy()  # Work with a copy
        self.item_type = item_type
        self.window = window  # Window object for indicators
        self.result = None
        
        # Configure window
        self.title(f"Edit {item_type} Parameters - {item_name}")
        self.geometry("650x550")  # Slightly taller for window height field
        self.resizable(True, True)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Setup UI
        self._create_widgets()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (650 // 2)
        y = (self.winfo_screenheight() // 2) - (550 // 2)
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Create dialog widgets"""
        # Header
        header_label = ctk.CTkLabel(
            self,
            text=f"{self.item_type}: {self.item_name}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        header_label.pack(pady=15, padx=20)
        
        ctk.CTkLabel(
            self,
            text="Edit parameters below:",
            font=ctk.CTkFont(size=12)
        ).pack(pady=5, padx=20, anchor="w")
        
        # Scrollable frame for parameters
        scroll_frame = ctk.CTkScrollableFrame(self, label_text="Parameters")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.param_entries = {}
        self.color_buttons = {}
        self.window_height_entry = None  # For window height
        
        # Add window height editor if this is an indicator in a dedicated window
        if self.window and self.window.window_num > 0 and self.item_type == "Indicator":
            height_frame = ctk.CTkFrame(scroll_frame, fg_color="#2B2B2B")  # Slightly darker background
            height_frame.pack(fill="x", pady=10, padx=5)
            
            ctk.CTkLabel(
                height_frame,
                text="🔲 Window Height:",
                font=ctk.CTkFont(size=13, weight="bold"),
                width=180,
                anchor="e"
            ).pack(side="left", padx=5, pady=10)
            
            self.window_height_entry = ctk.CTkEntry(
                height_frame,
                width=100,
                placeholder_text="e.g., 50"
            )
            self.window_height_entry.insert(0, str(self.window.height))
            self.window_height_entry.pack(side="left", padx=5, pady=10)
            
            ctk.CTkLabel(
                height_frame,
                text="(pixels)",
                font=ctk.CTkFont(size=10),
                text_color="gray"
            ).pack(side="left", padx=5)
            
            # Separator
            separator = ctk.CTkFrame(scroll_frame, height=2, fg_color="gray")
            separator.pack(fill="x", pady=5, padx=10)
        
        if not self.inputs:
            ctk.CTkLabel(
                scroll_frame,
                text="No parameters/inputs found",
                text_color="gray"
            ).pack(pady=20)
        else:
            for key, value in self.inputs.items():
                param_frame = ctk.CTkFrame(scroll_frame)
                param_frame.pack(fill="x", pady=5, padx=5)
                
                # Parameter name (read-only)
                ctk.CTkLabel(
                    param_frame,
                    text=f"{key}:",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=180,
                    anchor="e"
                ).pack(side="left", padx=5)
                
                # Check if this is a color parameter (smart detection)
                if is_color_parameter(key, value):
                    # Color parameter - show color button
                    color_value = value
                    try:
                        color_int = int(color_value)
                        r, g, b = mt4_color_to_rgb(color_int)
                        hex_color = rgb_to_hex(r, g, b)
                    except:
                        hex_color = '#808080'  # Gray default
                    
                    # Color button
                    color_btn = ctk.CTkButton(
                        param_frame,
                        text="",
                        width=40,
                        height=28,
                        fg_color=hex_color,
                        hover_color=hex_color,
                        command=lambda k=key: self.pick_color(k)
                    )
                    color_btn.pack(side="left", padx=5)
                    self.color_buttons[key] = color_btn
                    
                    # Entry for manual input (still show the number)
                    entry = ctk.CTkEntry(
                        param_frame,
                        width=250
                    )
                    entry.insert(0, str(value))
                    entry.pack(side="left", fill="x", expand=True, padx=5)
                    
                    # Update button color when entry changes
                    entry.bind('<KeyRelease>', lambda e, k=key: self.update_color_button(k))
                    
                    self.param_entries[key] = entry
                else:
                    # Regular parameter - show entry only
                    entry = ctk.CTkEntry(
                        param_frame,
                        width=350
                    )
                    entry.insert(0, str(value))
                    entry.pack(side="left", fill="x", expand=True, padx=5)
                    
                    self.param_entries[key] = entry
        
        # Button frame
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.cancel,
            fg_color="gray",
            width=100
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="Save",
            command=self.save,
            fg_color="green",
            width=100
        ).pack(side="right", padx=5)
    
    def pick_color(self, key: str):
        """Open color picker for a parameter"""
        # Get current color
        current_value = self.param_entries[key].get()
        try:
            color_int = int(current_value)
            r, g, b = mt4_color_to_rgb(color_int)
            initial_color = rgb_to_hex(r, g, b)
        except:
            initial_color = '#808080'
        
        # Open color chooser
        color = colorchooser.askcolor(
            title=f"Choose color for {key}",
            initialcolor=initial_color
        )
        
        if color[0]:  # color[0] is RGB tuple, color[1] is hex string
            r, g, b = [int(c) for c in color[0]]
            mt4_color = rgb_to_mt4_color(r, g, b)
            
            # Update entry
            self.param_entries[key].delete(0, "end")
            self.param_entries[key].insert(0, str(mt4_color))
            
            # Update button color
            self.update_color_button(key)
    
    def update_color_button(self, key: str):
        """Update color button appearance based on entry value"""
        if key not in self.color_buttons:
            return
        
        try:
            value = self.param_entries[key].get()
            color_int = int(value)
            r, g, b = mt4_color_to_rgb(color_int)
            hex_color = rgb_to_hex(r, g, b)
            
            self.color_buttons[key].configure(fg_color=hex_color, hover_color=hex_color)
        except:
            pass  # Invalid color value, keep current
    
    def save(self):
        """Save changes and close"""
        # Collect updated values
        updated_inputs = {}
        for key, entry in self.param_entries.items():
            updated_inputs[key] = entry.get()
        
        # Check if window height was edited
        if self.window_height_entry:
            try:
                new_height = int(self.window_height_entry.get())
                # Return dict with both inputs and window_height
                self.result = {
                    'inputs': updated_inputs,
                    'window_height': new_height
                }
            except ValueError:
                # Invalid height, just return inputs
                self.result = updated_inputs
        else:
            # No window height, just return inputs
            self.result = updated_inputs
        
        self.destroy()
    
    def cancel(self):
        """Cancel and close"""
        self.result = None
        self.destroy()


def edit_parameters(parent, item_name: str, inputs: Dict[str, str], item_type: str = "Indicator", window=None):
    """
    Open parameter editor dialog.
    
    Args:
        parent: Parent window
        item_name: Name of the indicator/expert
        inputs: Dictionary of current parameters
        item_type: "Indicator" or "Expert"
        window: Window object (for indicators, to edit window height)
        
    Returns:
        Updated inputs dictionary, or dict with 'inputs' and 'window_height' if window height changed
    """
    dialog = ParameterEditor(parent, item_name, inputs, item_type, window=window)
    parent.wait_window(dialog)
    return dialog.result
