"""
MT4 Color Converter Dialog
Convert between MT4 color codes, RGB values, and color names.
"""

import customtkinter as ctk
from tkinter import colorchooser, messagebox
try:
    import webcolors
    HAS_WEBCOLORS = True
except ImportError:
    HAS_WEBCOLORS = False


def rgb_to_bgr(rgb):
    """Convert RGB tuple to BGR tuple."""
    return (rgb[2], rgb[1], rgb[0])


def bgr_to_decimal(bgr):
    """Convert BGR tuple to decimal integer."""
    return (bgr[0] << 16) | (bgr[1] << 8) | bgr[2]


def decimal_to_bgr(code):
    """Convert decimal MT4 code to BGR tuple."""
    b = (code >> 16) & 0xFF
    g = (code >> 8) & 0xFF
    r = code & 0xFF
    return (r, g, b)


def get_closest_color_name(requested_color):
    """Find the closest color name for the given RGB values."""
    if not HAS_WEBCOLORS:
        return "N/A (install webcolors)"
    
    try:
        # Try to get exact color name first
        return webcolors.rgb_to_name(requested_color)
    except ValueError:
        # If no exact match, find the closest color
        min_distance = float('inf')
        closest_color = None
        
        for color_name in webcolors.names('css3'):
            rgb_color = webcolors.name_to_rgb(color_name)
            # Calculate Euclidean distance in RGB space
            distance = sum((requested_color[i] - rgb_color[i]) ** 2 for i in range(3))
            if distance < min_distance:
                min_distance = distance
                closest_color = color_name
        
        return closest_color


class MT4ColorConverter(ctk.CTkToplevel):
    """MT4 Color Code Converter Dialog"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        # Configure window
        self.title("MT4 Color Code Converter")
        self.geometry("500x600")
        self.resizable(False, False)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Setup UI
        self._create_widgets()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Create dialog widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="MT4 Color Code Converter",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header.pack(pady=10)
        
        # Choose Color button
        choose_btn = ctk.CTkButton(
            self,
            text="🎨 Choose Color from Picker",
            command=self.choose_color,
            width=250,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        choose_btn.pack(pady=10)
        
        # Separator
        separator1 = ctk.CTkFrame(self, height=2, fg_color="gray")
        separator1.pack(fill="x", padx=40, pady=10)
        
        # Color Name Section
        name_frame = ctk.CTkFrame(self)
        name_frame.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(
            name_frame,
            text="Color Name:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        name_entry_frame = ctk.CTkFrame(name_frame, fg_color="transparent")
        name_entry_frame.pack(fill="x", padx=10, pady=5)
        
        self.color_name_entry = ctk.CTkEntry(
            name_entry_frame,
            placeholder_text="e.g., red, blue, green",
            width=250
        )
        self.color_name_entry.pack(side="left", padx=5)
        self.color_name_entry.bind('<Return>', lambda e: self.show_code_from_name())
        
        ctk.CTkButton(
            name_entry_frame,
            text="Show Code",
            command=self.show_code_from_name,
            width=100
        ).pack(side="left", padx=5)
        
        # Separator
        separator2 = ctk.CTkFrame(self, height=2, fg_color="gray")
        separator2.pack(fill="x", padx=40, pady=10)
        
        # MT4 Code Section
        code_frame = ctk.CTkFrame(self)
        code_frame.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(
            code_frame,
            text="MT4 Color Code:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        code_entry_frame = ctk.CTkFrame(code_frame, fg_color="transparent")
        code_entry_frame.pack(fill="x", padx=10, pady=5)
        
        self.code_entry = ctk.CTkEntry(
            code_entry_frame,
            placeholder_text="e.g., 255, 16711680",
            width=250
        )
        self.code_entry.pack(side="left", padx=5)
        self.code_entry.bind('<Return>', lambda e: self.show_color_from_code())
        
        ctk.CTkButton(
            code_entry_frame,
            text="Show Color",
            command=self.show_color_from_code,
            width=100
        ).pack(side="left", padx=5)
        
        # Copy/Paste buttons
        btn_frame = ctk.CTkFrame(code_frame, fg_color="transparent")
        btn_frame.pack(pady=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Copy Code",
            command=self.copy_code,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Paste Code",
            command=self.paste_code,
            width=120
        ).pack(side="left", padx=5)
        
        # Results Section
        results_frame = ctk.CTkFrame(self)
        results_frame.pack(pady=15, padx=20, fill="x")
        
        # Color code label
        self.color_code_label = ctk.CTkLabel(
            results_frame,
            text="MT4 Color Code: -",
            font=ctk.CTkFont(size=13)
        )
        self.color_code_label.pack(pady=5)
        
        # Color preview (BETWEEN code and name)
        self.color_preview = ctk.CTkFrame(
            results_frame,
            width=200,
            height=60,
            fg_color="white",
            border_width=2,
            border_color="gray"
        )
        self.color_preview.pack(pady=10)
        self.color_preview.pack_propagate(False)
        
        # Color name label
        self.color_name_label = ctk.CTkLabel(
            results_frame,
            text="Color Name: -",
            font=ctk.CTkFont(size=13)
        )
        self.color_name_label.pack(pady=5)
        
        # Close button
        close_btn = ctk.CTkButton(
            self,
            text="Close",
            command=self.destroy,
            fg_color="gray",
            width=100
        )
        close_btn.pack(pady=10)
    
    def choose_color(self):
        """Open color chooser and update MT4 color code and color name."""
        color = colorchooser.askcolor(title="Choose a color")
        if color[0]:
            rgb = tuple(int(c) for c in color[0])
            # Convert RGB to BGR
            bgr = rgb_to_bgr(rgb)
            # Convert BGR to decimal
            mt4_code = bgr_to_decimal(bgr)
            # Get color name
            color_name = get_closest_color_name(rgb)
            # Update labels and entry
            self.color_code_label.configure(text=f"MT4 Color Code: {mt4_code}")
            self.color_name_label.configure(text=f"Color Name: {color_name}")
            self.code_entry.delete(0, "end")
            self.code_entry.insert(0, str(mt4_code))
            # Update color preview
            hex_color = f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'
            self.color_preview.configure(fg_color=hex_color)
    
    def show_color_from_code(self):
        """Display color and color name from entered MT4 code."""
        try:
            code = int(self.code_entry.get())
            bgr = decimal_to_bgr(code)
            rgb = (bgr[2], bgr[1], bgr[0])  # Convert BGR to RGB for display
            hex_color = f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'
            # Get color name
            color_name = get_closest_color_name(rgb)
            # Update UI
            self.color_preview.configure(fg_color=hex_color)
            self.color_code_label.configure(text=f"MT4 Color Code: {code}")
            self.color_name_label.configure(text=f"Color Name: {color_name}")
        except ValueError:
            self.color_code_label.configure(text="Invalid code!")
            self.color_name_label.configure(text="Color Name: -")
    
    def show_code_from_name(self):
        """Display MT4 code and color from entered color name."""
        if not HAS_WEBCOLORS:
            messagebox.showwarning(
                "Module Not Found",
                "The 'webcolors' module is required for this feature.\n\n"
                "Install it with: pip install webcolors"
            )
            return
        
        try:
            color_name = self.color_name_entry.get().lower().strip()
            if not color_name:
                return
            
            # Try to get RGB from color name
            try:
                rgb = webcolors.name_to_rgb(color_name)
            except ValueError:
                # Try to find closest color name match
                closest_name = None
                
                for name in webcolors.names('css3'):
                    if color_name in name.lower():
                        rgb = webcolors.name_to_rgb(name)
                        closest_name = name
                        break
                
                if closest_name is None:
                    self.color_name_label.configure(text="Color Name: Not found")
                    return
                
                color_name = closest_name
            
            # Convert RGB to BGR
            bgr =rgb_to_bgr(rgb)
            # Convert BGR to decimal
            mt4_code = bgr_to_decimal(bgr)
            # Update UI
            hex_color = f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'
            self.color_preview.configure(fg_color=hex_color)
            self.color_code_label.configure(text=f"MT4 Color Code: {mt4_code}")
            self.color_name_label.configure(text=f"Color Name: {color_name}")
            self.code_entry.delete(0, "end")
            self.code_entry.insert(0, str(mt4_code))
        except Exception as e:
            self.color_name_label.configure(text="Color Name: Error")
    
    def copy_code(self):
        """Copy MT4 color code to clipboard."""
        code = self.code_entry.get()
        if code:
            self.clipboard_clear()
            self.clipboard_append(code)
            self.color_code_label.configure(text=f"✓ Copied: {code}")
    
    def paste_code(self):
        """Paste from clipboard to code entry."""
        try:
            code = self.clipboard_get()
            self.code_entry.delete(0, "end")
            self.code_entry.insert(0, code)
            self.show_color_from_code()
        except:
            pass  # Clipboard empty or invalid


def open_color_converter(parent):
    """Open MT4 Color Converter dialog"""
    dialog = MT4ColorConverter(parent)
    dialog.wait_window()
