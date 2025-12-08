"""
Find & Copy Indicators Dialog
Finds indicators used in a template and copies their files from a source folder.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import shutil

from core.tpl_parser import parse_tpl_file


class FindCopyIndicatorsDialog(ctk.CTkToplevel):
    """Dialog for finding and copying indicator files"""
    
    def __init__(self, parent, current_template=None, current_filepath=""):
        super().__init__(parent)
        
        self.current_template =current_template
        self.current_filepath = current_filepath
        
        # Configure window
        self.title("Find & Copy Indicators")
        self.geometry("700x500")
        self.resizable(True, True)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Setup UI
        self._create_widgets()
        
        # If template is loaded, use it
        if current_filepath:
            self.tpl_entry.insert(0, current_filepath)
            if current_template:
                self._show_template_indicators()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Create dialog widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="Find & Copy Indicators",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header.pack(pady=15)
        
        # Description
        desc = ctk.CTkLabel(
            self,
            text="Extract indicator names from template and copy their files from a folder",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        desc.pack(pady=5)
        
        # Template selection
        tpl_frame = ctk.CTkFrame(self)
        tpl_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            tpl_frame,
            text="Template File (.tpl):",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        tpl_entry_frame = ctk.CTkFrame(tpl_frame, fg_color="transparent")
        tpl_entry_frame.pack(fill="x", padx=10, pady=5)
        
        self.tpl_entry = ctk.CTkEntry(
            tpl_entry_frame,
            placeholder_text="Select template file..."
        )
        self.tpl_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ctk.CTkButton(
            tpl_entry_frame,
            text="Browse",
            command=self.select_template,
            width=100
        ).pack(side="left")
        
        # Indicators folder
        folder_frame = ctk.CTkFrame(self)
        folder_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            folder_frame,
            text="Indicators Source Folder:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        folder_entry_frame = ctk.CTkFrame(folder_frame, fg_color="transparent")
        folder_entry_frame.pack(fill="x", padx=10, pady=5)
        
        self.folder_entry = ctk.CTkEntry(
            folder_entry_frame,
            placeholder_text="Select folder containing indicator files..."
        )
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ctk.CTkButton(
            folder_entry_frame,
            text="Browse",
            command=self.select_folder,
            width=100
        ).pack(side="left")
        
        # Found indicators display
        found_frame = ctk.CTkFrame(self)
        found_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(
            found_frame,
            text="Indicators in Template:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        self.indicators_text = ctk.CTkTextbox(
            found_frame,
            height=150,
            font=ctk.CTkFont(size=11)
        )
        self.indicators_text.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Buttons
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="Close",
            command=self.destroy,
            fg_color="gray",
            width=100
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="Find & Copy",
            command=self.process,
            fg_color="green",
            width=120
        ).pack(side="right", padx=5)
    
    def select_template(self):
        """Select template file"""
        filepath = filedialog.askopenfilename(
            title="Select Template File",
            filetypes=[("Template Files", "*.tpl"), ("All Files", "*.*")]
        )
        
        if filepath:
            self.tpl_entry.delete(0, "end")
            self.tpl_entry.insert(0, filepath)
            self._load_and_show_indicators(filepath)
    
    def select_folder(self):
        """Select indicators folder"""
        folderpath = filedialog.askdirectory(title="Select Indicators Folder")
        
        if folderpath:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folderpath)
    
    def _show_template_indicators(self):
        """Show indicators from current template"""
        if not self.current_template:
            return
        
        indicators = set()
        for window_num, indicator in self.current_template.get_all_indicators():
            if indicator.expert and indicator.expert.name:
                # Get basename if path
                indicators.add(indicator.expert.name.split("\\")[-1])
            elif indicator.name and indicator.name != "main":
                indicators.add(indicator.name)
        
        self._display_indicators(indicators)
    
    def _load_and_show_indicators(self, filepath):
        """Load template and show its indicators"""
        try:
            template, encoding = parse_tpl_file(filepath)
            
            indicators = set()
            for window_num, indicator in template.get_all_indicators():
                if indicator.expert and indicator.expert.name:
                    indicators.add(indicator.expert.name.split("\\")[-1])
                elif indicator.name and indicator.name != "main":
                    indicators.add(indicator.name)
            
            self._display_indicators(indicators)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load template:\n{str(e)}")
    
    def _display_indicators(self, indicators):
        """Display found indicators in textbox"""
        self.indicators_text.delete("1.0", "end")
        
        if not indicators:
            self.indicators_text.insert("1.0", "No indicators found in template.")
            return
        
        text = f"Found {len(indicators)} indicator(s):\n\n"
        for ind in sorted(indicators):
            text += f"  • {ind}\n"
        
        self.indicators_text.insert("1.0", text)
    
    def process(self):
        """Find and copy indicator files"""
        tpl_path = self.tpl_entry.get()
        indicators_dir = self.folder_entry.get()
        
        if not tpl_path or not indicators_dir:
            messagebox.showerror("Error", "Please select both template file and indicators folder.")
            return
        
        if not os.path.exists(tpl_path):
            messagebox.showerror("Error", "Template file not found.")
            return
        
        if not os.path.exists(indicators_dir):
            messagebox.showerror("Error", "Indicators folder not found.")
            return
        
        try:
            # Load template if not already loaded
            if self.current_template and self.current_filepath == tpl_path:
                template = self.current_template
            else:
                template, encoding = parse_tpl_file(tpl_path)
            
            # Extract indicators
            indicators = set()
            for window_num, indicator in template.get_all_indicators():
                if indicator.expert and indicator.expert.name:
                    indicators.add(indicator.expert.name.split("\\")[-1])
                elif indicator.name and indicator.name != "main":
                    indicators.add(indicator.name)
            
            if not indicators:
                messagebox.showinfo("Info", "No indicators found in template.")
                return
            
            # Lowercase for case-insensitive matching
            indicators_lower = {i.lower() for i in indicators}
            indicators_original = {i.lower(): i for i in indicators}  # Map lowercase to original
            
            # Create destination folder
            tpl_name = os.path.splitext(os.path.basename(tpl_path))[0]
            tpl_dir = os.path.dirname(tpl_path)
            dest_folder = os.path.join(tpl_dir, tpl_name + "_indicators")
            os.makedirs(dest_folder, exist_ok=True)
            
            # Find and copy indicators - track what was found
            found_indicators = set()
            copied_files = []
            
            for root, dirs, files in os.walk(indicators_dir):
                for file in files:
                    base, ext = os.path.splitext(file)
                    if base.lower() in indicators_lower:
                        # Mark as found
                        found_indicators.add(base.lower())
                        
                        # Preserve folder structure
                        rel_path = os.path.relpath(root, indicators_dir)
                        dest_dir = os.path.join(dest_folder, rel_path)
                        os.makedirs(dest_dir, exist_ok=True)
                        
                        src_file = os.path.join(root, file)
                        dest_file = os.path.join(dest_dir, file)
                        shutil.copy2(src_file, dest_file)
                        copied_files.append(file)
            
            # Determine which indicators were NOT found
            not_found = indicators_lower - found_indicators
            not_found_names = [indicators_original[i] for i in not_found]
            
            # Build result message
            result_msg = f"✅ Copied {len(copied_files)} file(s) to:\n{dest_folder}\n\n"
            
            if found_indicators:
                result_msg += f"📁 Found ({len(found_indicators)}):\n"
                for ind in sorted([indicators_original[i] for i in found_indicators]):
                    result_msg += f"  ✓ {ind}\n"
            
            if not_found_names:
                result_msg += f"\n❌ NOT FOUND ({len(not_found_names)}):\n"
                for ind in sorted(not_found_names):
                    result_msg += f"  ✗ {ind}\n"
                result_msg += f"\n⚠️ These {len(not_found_names)} indicator(s) must be manually added."
            
            # Show results
            if copied_files:
                messagebox.showinfo("Results", result_msg)
            else:
                messagebox.showwarning("No Files Copied", "No matching indicator files found.")
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")


def open_find_copy_indicators(parent, current_template=None, current_filepath=""):
    """Open Find & Copy Indicators dialog"""
    dialog = FindCopyIndicatorsDialog(parent, current_template, current_filepath)
    dialog.wait_window()
