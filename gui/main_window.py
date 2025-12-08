"""
Main Window for MT4 Template Editor
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

from core.tpl_parser import parse_tpl_file
from core.tpl_writer import write_tpl_file
from core.backup_manager import create_backup
from core.template_model import Template
from gui.dialogs.import_wizard import ImportWizard


class MainWindow(ctk.CTk):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Current template
        self.current_template: Template = None
        self.current_filepath = ""
        self.current_encoding = "utf-8"
        self.is_modified = False
        
        # Configure window
        self.title("MT4 Template Editor")
        self.geometry("1100x750")
        
        # Setup UI
        self._create_menu()
        self._create_widgets()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (1100 // 2)
        y = (self.winfo_screenheight() // 2) - (750 // 2)
        self.geometry(f"+{x}+{y}")
        
        # Protocol handler for window close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _create_menu(self):
        """Create menu bar"""
        # Note: CustomTkinter doesn't have native menu support
        # We'll use a frame with buttons instead
        menu_frame = ctk.CTkFrame(self, height=40)
        menu_frame.pack(fill="x", padx=5, pady=5)
        
        # File menu
        ctk.CTkButton(
            menu_frame,
            text="Open Template",
            command=self.open_file,
            width=120,
            height=32
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            menu_frame,
            text="Save",
            command=self.save_file,
            width=80,
            height=32
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            menu_frame,
            text="Save As...",
            command=self.save_file_as,
            width=100,
            height=32
        ).pack(side="left", padx=2)
        
        # Separator
        ctk.CTkLabel(menu_frame, text="|", width=20).pack(side="left", padx=5)
        
        # Import button (highlighted)
        ctk.CTkButton(
            menu_frame,
            text="Import from Template",
            command=self.import_from_template,
            width=150,
            height=32,
            fg_color="green"
        ).pack(side="left", padx=2)
        
        # Color Converter button
        ctk.CTkButton(
            menu_frame,
            text="🎨 Colors",
            command=self.open_color_converter,
            width=100,
            height=32,
            fg_color="#9C27B0"
        ).pack(side="left", padx=2)
        
        # Find Indicators button
        ctk.CTkButton(
            menu_frame,
            text="📁 Find Indicators",
            command=self.open_find_indicators,
            width=130,
            height=32,
            fg_color="#FF5722"  # Deep orange
        ).pack(side="left", padx=2)
        
        # Theme switcher
        ctk.CTkLabel(menu_frame, text="|", width=20).pack(side="right", padx=5)
        
        self.theme_var = ctk.StringVar(value="dark")
        theme_switch = ctk.CTkSegmentedButton(
            menu_frame,
            values=["Light", "Dark"],
            command=self.change_theme,
            width=150,
            height=32
        )
        theme_switch.set("Dark")
        theme_switch.pack(side="right", padx=5)
    
    def _create_widgets(self):
        """Create main widgets"""
        # Header (smaller)
        self.header_label = ctk.CTkLabel(
            self,
            text="MT4 Template Editor",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.header_label.pack(pady=2)
        
        # Info frame (minimal padding)
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(fill="x", padx=20, pady=2)
        
        self.file_label = ctk.CTkLabel(
            info_frame,
            text="No template loaded",
            font=ctk.CTkFont(size=11)
        )
        self.file_label.pack(pady=3, padx=10, anchor="w")
        
        # Tabbed interface (minimal padding)
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=2)
        
        # Add tabs
        self.tabview.add("Overview")
        self.tabview.add("Indicators")
        self.tabview.add("Expert Advisors")
        self.tabview.add("Objects")
        
        # Populate tabs
        self._create_overview_tab()
        self._create_indicators_tab()
        self._create_experts_tab()
        self._create_objects_tab()
        
        # Status bar
        self.status_label = ctk.CTkLabel(
            self,
            text="Ready",
            font=ctk.CTkFont(size=11),
            anchor="w"
        )
        self.status_label.pack(fill="x", padx=20, pady=5)
    
    def _create_overview_tab(self):
        """Create overview tab"""
        tab = self.tabview.tab("Overview")
        
        self.overview_text = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=12))
        self.overview_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.update_overview()
    
    def _create_indicators_tab(self):
        """Create indicators tab"""
        tab = self.tabview.tab("Indicators")
        
        # Search frame at top
        search_frame = ctk.CTkFrame(tab)
        search_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            search_frame,
            text="🔍 Search:",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=5)
        
        self.indicator_search = ctk.CTkEntry(
            search_frame,
            placeholder_text="Type indicator name...",
            width=300
        )
        self.indicator_search.pack(side="left", padx=5, fill="x", expand=True)
        self.indicator_search.bind('<KeyRelease>', lambda e: self.update_indicators_list())
        
        ctk.CTkButton(
            search_frame,
            text="Clear",
            command=self.clear_indicator_search,
            width=60,
            height=28
        ).pack(side="left", padx=5)
        
        # Scrollable frame for indicators
        self.indicators_scroll = ctk.CTkScrollableFrame(tab)
        self.indicators_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.update_indicators_list()
    
    def clear_indicator_search(self):
        """Clear search box and refresh list"""
        self.indicator_search.delete(0, "end")
        self.update_indicators_list()
    
    def _create_experts_tab(self):
        """Create experts tab"""
        tab = self.tabview.tab("Expert Advisors")
        
        self.experts_scroll = ctk.CTkScrollableFrame(tab)
        self.experts_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.update_experts_list()
    
    def _create_objects_tab(self):
        """Create objects tab"""
        tab = self.tabview.tab("Objects")
        
        # Add clear button
        btn_frame = ctk.CTkFrame(tab)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Clear All Objects",
            command=self.clear_all_objects,
            fg_color="red",
            width=150
        ).pack(side="left")
        
        self.objects_scroll = ctk.CTkScrollableFrame(tab)
        self.objects_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.update_objects_list()
    
    def open_file(self):
        """Open a template file"""
        filepath = filedialog.askopenfilename(
            title="Open MT4 Template",
            filetypes=[("Template Files", "*.tpl"), ("All Files", "*.*")]
        )
        
        if filepath:
            self.load_template(filepath)
    
    def load_template(self, filepath: str):
        """Load and parse a template file"""
        try:
            self.status_label.configure(text="Loading template...")
            self.update()
            
            template, encoding = parse_tpl_file(filepath)
            
            self.current_template = template
            self.current_filepath = filepath
            self.current_encoding = encoding
            self.is_modified = False
            
            self.file_label.configure(
                text=f"File: {os.path.basename(filepath)} | Encoding: {encoding}"
            )
            
            # Update all views
            self.update_overview()
            self.update_indicators_list()
            self.update_experts_list()
            self.update_objects_list()
            
            self.status_label.configure(text=f"Loaded: {filepath}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load template:\n{str(e)}")
            self.status_label.configure(text="Error loading file")
    
    def save_file(self):
        """Save current template"""
        if not self.current_template:
            messagebox.showwarning("Warning", "No template loaded")
            return
        
        if not self.current_filepath:
            self.save_file_as()
            return
        
        self.save_template(self.current_filepath)
    
    def save_file_as(self):
        """Save template as new file"""
        if not self.current_template:
            messagebox.showwarning("Warning", "No template loaded")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Save Template As",
            defaultextension=".tpl",
            filetypes=[("Template Files", "*.tpl"), ("All Files", "*.*")]
        )
        
        if filepath:
            self.save_template(filepath)
    
    def save_template(self, filepath: str):
        """Save template to file"""
        try:
            self.status_label.configure(text="Saving template...")
            self.update()
            
            # Create backup if file exists
            if os.path.exists(filepath):
                backup_path = create_backup(filepath)
                print(f"Backup created: {backup_path}")
            
            # Write template
            write_tpl_file(self.current_template, filepath, self.current_encoding)
            
            self.current_filepath = filepath
            self.is_modified = False
            
            self.file_label.configure(
                text=f"File: {os.path.basename(filepath)} | Encoding: {self.current_encoding}"
            )
            
            self.status_label.configure(text=f"Saved: {filepath}")
            messagebox.showinfo("Success", "Template saved successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save template:\n{str(e)}")
            self.status_label.configure(text="Error saving file")
    
    def import_from_template(self):
        """Open import wizard"""
        if not self.current_template:
            messagebox.showwarning(
                "Warning",
                "Please open a template first before importing from another template."
            )
            return
        
        wizard = ImportWizard(self, self.current_template)
        wizard.wait_window()
        
        # Refresh views if import was successful
        if hasattr(wizard, 'result') and wizard.result:
            self.is_modified = True
            self.update_overview()
            self.update_indicators_list()
            self.update_experts_list()
            self.status_label.configure(text="Import completed")
    
    def clear_all_objects(self):
        """Clear all graphical objects"""
        if not self.current_template:
            return
        
        confirm = messagebox.askyesno(
            "Confirm",
            "Are you sure you want to remove ALL graphical objects?"
        )
        
        if confirm:
            # Clear chart objects
            self.current_template.chart_objects = []
            
            # Clear indicator objects
            for window in self.current_template.windows:
                for indicator in window.indicators:
                    indicator.objects = []
            
            self.is_modified = True
            self.update_objects_list()
            self.status_label.configure(text="All objects cleared")
    
    def update_overview(self):
        """Update overview tab"""
        self.overview_text.delete("1.0", "end")
        
        if not self.current_template:
            self.overview_text.insert("1.0", "No template loaded\n\nUse 'Open Template' to load a .tpl file.")
            return
        
        # Build overview
        overview = "=" * 60 + "\n"
        overview += "TEMPLATE OVERVIEW\n"
        overview += "=" * 60 + "\n\n"
        
        # Chart info
        symbol = self.current_template.chart_properties.get('symbol', 'Unknown')
        period = self.current_template.chart_properties.get('period', 'Unknown')
        
        overview += f"Symbol: {symbol}\n"
        overview += f"Period: {period}\n\n"
        
        # Statistics
        num_windows = len(self.current_template.windows)
        num_indicators = len(self.current_template.get_all_indicators())
        num_experts = len(self.current_template.experts)
        num_objects = len(self.current_template.get_all_objects())
        
        overview += "Statistics:\n"
        overview += f"  Windows: {num_windows}\n"
        overview += f"  Indicators: {num_indicators}\n"
        overview += f"  Expert Advisors: {num_experts}\n"
        overview += f"  Graphical Objects: {num_objects}\n\n"
        
        # Windows breakdown
        overview += "=" * 60 + "\n"
        overview += "WINDOWS\n"
        overview += "=" * 60 + "\n\n"
        
        for window in self.current_template.windows:
            overview += f"Window {window.window_num} (Height: {window.height})\n"
            overview += f"  Indicators: {len(window.indicators)}\n"
            for ind in window.indicators:
                expert_info = f" [{ind.expert.name}]" if ind.expert else ""
                overview += f"    • {ind.name}{expert_info}\n"
            overview += "\n"
        
        # Experts
        if self.current_template.experts:
            overview += "=" * 60 + "\n"
            overview += "EXPERT ADVISORS\n"
            overview += "=" * 60 + "\n\n"
            
            for expert in self.current_template.experts:
                overview += f"• {expert.name}\n"
                overview += f"  Window: {expert.window_num}\n"
                overview += f"  Inputs: {len(expert.inputs)}\n\n"
        
        self.overview_text.insert("1.0", overview)
    
    def update_indicators_list(self):
        """Update indicators list"""
        # Clear existing
        for widget in self.indicators_scroll.winfo_children():
            widget.destroy()
        
        if not self.current_template:
            ctk.CTkLabel(
                self.indicators_scroll,
                text="No template loaded"
            ).pack(pady=20)
            return
        
        indicators = self.current_template.get_all_indicators()
        
        if not indicators:
            ctk.CTkLabel(
                self.indicators_scroll,
                text="No indicators found"
            ).pack(pady=20)
            return
        
        # Get search query
        search_query = ""
        if hasattr(self, 'indicator_search'):
            search_query = self.indicator_search.get().lower().strip()
        
        # Filter indicators based on search (ONLY expert.name)
        filtered_indicators = []
        for window_num, indicator in indicators:
            # Search ONLY in expert name
            if indicator.expert and indicator.expert.name:
                expert_name = indicator.expert.name.lower()
                if not search_query or search_query in expert_name:
                    filtered_indicators.append((window_num, indicator))
            elif not search_query:
                # If no search query, show all indicators
                filtered_indicators.append((window_num, indicator))
        
        # Show filtered results count if searching
        if search_query:
            count_label = ctk.CTkLabel(
                self.indicators_scroll,
                text=f"Found {len(filtered_indicators)} of {len(indicators)} indicators",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            count_label.pack(pady=5)
        
        if not filtered_indicators:
            ctk.CTkLabel(
                self.indicators_scroll,
                text=f"No indicators match '{search_query}'"
            ).pack(pady=20)
            return
        
        for window_num, indicator in filtered_indicators:
            frame = ctk.CTkFrame(self.indicators_scroll)
            frame.pack(fill="x", pady=5, padx=5)
            
            # Left side: Info
            info_frame = ctk.CTkFrame(frame, fg_color="transparent")
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=5)
            
            expert_name = indicator.expert.name if indicator.expert else "None"
            
            ctk.CTkLabel(
                info_frame,
                text=f"Window {window_num}: {indicator.name}",
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w"
            ).pack(anchor="w")
            
            ctk.CTkLabel(
                info_frame,
                text=f"Expert: {expert_name}",
                font=ctk.CTkFont(size=11),
                text_color="gray",
                anchor="w"
            ).pack(anchor="w")
            
            # Right side: Action buttons
            btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
            btn_frame.pack(side="right", padx=10, pady=5)
            
            # Edit button
            ctk.CTkButton(
                btn_frame,
                text="Edit",
                command=lambda wnum=window_num, ind=indicator: self.edit_indicator(wnum, ind),
                width=80,
                height=28
            ).pack(side="left", padx=2)
            
            # Delete button
            ctk.CTkButton(
                btn_frame,
                text="Delete",
                command=lambda wnum=window_num, ind=indicator: self.delete_indicator(wnum, ind),
                width=80,
                height=28,
                fg_color="red",
                hover_color="darkred"
            ).pack(side="left", padx=2)
    
    def update_experts_list(self):
        """Update experts list"""
        # Clear existing
        for widget in self.experts_scroll.winfo_children():
            widget.destroy()
        
        if not self.current_template:
            ctk.CTkLabel(
                self.experts_scroll,
                text="No template loaded"
            ).pack(pady=20)
            return
        
        if not self.current_template.experts:
            ctk.CTkLabel(
                self.experts_scroll,
                text="No expert advisors found"
            ).pack(pady=20)
            return
        
        for expert in self.current_template.experts:
            frame = ctk.CTkFrame(self.experts_scroll)
            frame.pack(fill="x", pady=5, padx=5)
            
            # Left side: Info
            info_frame = ctk.CTkFrame(frame, fg_color="transparent")
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=5)
            
            ctk.CTkLabel(
                info_frame,
                text=expert.name,
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w"
            ).pack(anchor="w")
            
            ctk.CTkLabel(
                info_frame,
                text=f"Window: {expert.window_num} | Inputs: {len(expert.inputs)}",
                font=ctk.CTkFont(size=11),
                text_color="gray",
                anchor="w"
            ).pack(anchor="w")
            
            # Right side: Action buttons
            btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
            btn_frame.pack(side="right", padx=10, pady=5)
            
            # Edit button
            ctk.CTkButton(
                btn_frame,
                text="Edit",
                command=lambda exp=expert: self.edit_expert(exp),
                width=80,
                height=28
            ).pack(side="left", padx=2)
            
            # Delete button
            ctk.CTkButton(
                btn_frame,
                text="Delete",
                command=lambda exp=expert: self.delete_expert(exp),
                width=80,
                height=28,
                fg_color="red",
                hover_color="darkred"
            ).pack(side="left", padx=2)
    
    def update_objects_list(self):
        """Update objects list"""
        # Clear existing
        for widget in self.objects_scroll.winfo_children():
            widget.destroy()
        
        if not self.current_template:
            ctk.CTkLabel(
                self.objects_scroll,
                text="No template loaded"
            ).pack(pady=20)
            return
        
        objects = self.current_template.get_all_objects()
        
        if not objects:
            ctk.CTkLabel(
                self.objects_scroll,
                text="No objects found"
            ).pack(pady=20)
            return
        
        ctk.CTkLabel(
            self.objects_scroll,
            text=f"Total Objects: {len(objects)}",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        # Group by type
        type_counts = {}
        for obj in objects:
            obj_type = obj.type
            type_counts[obj_type] = type_counts.get(obj_type, 0) + 1
        
        for obj_type, count in sorted(type_counts.items()):
            ctk.CTkLabel(
                self.objects_scroll,
                text=f"Type {obj_type}: {count} objects",
                font=ctk.CTkFont(size=12)
            ).pack(anchor="w", padx=20, pady=2)
    
    def change_theme(self, theme: str):
        """Change application theme"""
        if theme == "Light":
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("dark")
    
    def delete_indicator(self, window_num: int, indicator):
        """Delete an indicator"""
        indicator_display_name = indicator.expert.name if indicator.expert else indicator.name
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete indicator '{indicator_display_name}'?"
        )
        
        if confirm:
            # Find and remove from window
            window = self.current_template.get_window(window_num)
            if window:
                window.remove_indicator(indicator)
                
                # Clean up empty windows
                self.current_template.clean_empty_windows()
                
                self.is_modified = True
                self.update_indicators_list()
                self.update_overview()
                self.status_label.configure(text=f"Deleted '{indicator_display_name}' - Remember to SAVE!")
                
                # Show reminder to save
                messagebox.showinfo(
                    "Indicator Deleted",
                    f"Indicator '{indicator_display_name}' has been deleted.\n\n"
                    "⚠️ Don't forget to SAVE the template to apply changes!"
                )
    
    def delete_expert(self, expert):
        """Delete an expert advisor"""
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete expert '{expert.name}'?"
        )
        
        if confirm:
            self.current_template.remove_expert(expert)
            self.is_modified = True
            self.update_experts_list()
            self.update_overview()
            self.status_label.configure(text=f"Deleted expert: {expert.name}")
    
    def edit_indicator(self, window_num: int, indicator):
        """Edit indicator parameters"""
        from gui.dialogs.parameter_editor import edit_parameters
        
        if not indicator.expert or not indicator.expert.inputs:
            messagebox.showinfo(
                "No Parameters",
                f"Indicator '{indicator.name}' has no editable parameters."
            )
            return
        
        # Get window info
        window = self.current_template.get_window(window_num)
        
        # Open parameter editor with window info
        updated = edit_parameters(
            self,
            indicator.name,
            indicator.expert.inputs,
            "Indicator",
            window=window
        )
        
        if updated:
            # Update the inputs
            indicator.expert.inputs = updated.get('inputs', updated)
            
            # Update window height if changed and window exists
            if isinstance(updated, dict) and 'window_height' in updated and window:
                window.height = updated['window_height']
            
            self.is_modified = True
            self.status_label.configure(text=f"Updated parameters for: {indicator.name}")
            self.update_overview()  # Refresh to show new height
    
    def edit_expert(self, expert):
        """Edit expert advisor parameters"""
        from gui.dialogs.parameter_editor import edit_parameters
        
        if not expert.inputs:
            messagebox.showinfo(
                "No Parameters",
                f"Expert '{expert.name}' has no editable parameters."
            )
            return
        
        # Open parameter editor
        updated = edit_parameters(
            self,
            expert.name,
            expert.inputs,
            "Expert Advisor"
        )
        
        if updated:
            # Update the inputs
            expert.inputs = updated
            self.is_modified = True
            self.status_label.configure(text=f"Updated parameters for: {expert.name}")
   
    def open_color_converter(self):
        """Open MT4 Color Converter dialog"""
        from gui.dialogs.color_converter import open_color_converter
        open_color_converter(self)
    
    def open_find_indicators(self):
        """Open Find & Copy Indicators dialog"""
        from gui.dialogs.find_indicators import open_find_copy_indicators
        open_find_copy_indicators(self, self.current_template, self.current_filepath)
   
    def on_closing(self):
        """Handle window close"""
        if self.is_modified:
            result = messagebox.askyesnocancel(
                "Unsaved Changes",
                "You have unsaved changes. Do you want to save before closing?"
            )
            
            if result is None:  # Cancel
                return
            elif result:  # Yes
                self.save_file()
        
        self.destroy()


def start_gui():
    """Start the GUI application"""
    # Set appearance
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # Create and run app
    app = MainWindow()
    app.mainloop()
