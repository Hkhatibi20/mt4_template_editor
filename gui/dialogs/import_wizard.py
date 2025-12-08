"""
Import Wizard Dialog
Multi-step wizard for importing indicators and experts from another template.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import List, Tuple, Optional
import os

from core.tpl_parser import parse_tpl_file
from core.template_model import Template, Indicator, Expert


class ImportWizard(ctk.CTkToplevel):
    """Wizard dialog for importing items from another template"""
    
    def __init__(self, parent, current_template: Template):
        super().__init__(parent)
        
        self.current_template = current_template
        self.source_template: Optional[Template] = None
        self.source_filepath = ""
        self.source_encoding = ""
        
        self.selected_items: List[Tuple[str, any, int]] = []  # (type, item, target_window)
        self.conflict_strategy = "skip"
        
        # Configure window
        self.title("Import from Template")
        self.geometry("900x700")
        self.resizable(True, True)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Current step
        self.current_step = 1
        
        # Setup UI
        self._create_widgets()
        self._show_step(1)
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.winfo_screenheight() // 2) - (700 // 2)
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Create all wizard widgets"""
        # Header
        self.header_label = ctk.CTkLabel(
            self,
            text="Import from Template - Step 1: Select Source File",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.header_label.pack(pady=20, padx=20, fill="x")
        
        # Content frame (will be swapped based on step)
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Step frames (create all but hide)
        self.step1_frame = self._create_step1()
        self.step2_frame = self._create_step2()
        self.step3_frame = self._create_step3()
        self.step4_frame = self._create_step4()
        
        # Button frame
        self.button_frame = ctk.CTkFrame(self)
        self.button_frame.pack(pady=10, padx=20, fill="x")
        
        self.cancel_btn = ctk.CTkButton(
            self.button_frame,
            text="Cancel",
            command=self.cancel,
            fg_color="gray",
            width=100
        )
        self.cancel_btn.pack(side="right", padx=5)
        
        self.next_btn = ctk.CTkButton(
            self.button_frame,
            text="Next →",
            command=self.next_step,
            width=100
        )
        self.next_btn.pack(side="right", padx=5)
        
        self.back_btn = ctk.CTkButton(
            self.button_frame,
            text="← Back",
            command=self.previous_step,
            state="disabled",
            width=100
        )
        self.back_btn.pack(side="right", padx=5)
    
    def _create_step1(self):
        """Step 1: Select source file"""
        frame = ctk.CTkFrame(self.content_frame)
        
        ctk.CTkLabel(
            frame,
            text="Select the template file to import from:",
            font=ctk.CTkFont(size=14)
        ).pack(pady=20, padx=20, anchor="w")
        
        # File selection
        file_frame = ctk.CTkFrame(frame)
        file_frame.pack(pady=10, padx=20, fill="x")
        
        self.file_entry = ctk.CTkEntry(file_frame, placeholder_text="No file selected")
        self.file_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            file_frame,
            text="Browse...",
            command=self.browse_file,
            width=100
        ).pack(side="right")
        
        # Info label
        self.step1_info = ctk.CTkLabel(
            frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.step1_info.pack(pady=20, padx=20, anchor="w")
        
        return frame
    
    def _create_step2(self):
        """Step 2: Select items to import"""
        frame = ctk.CTkFrame(self.content_frame)
        
        ctk.CTkLabel(
            frame,
            text="Select indicators and experts to import:",
            font=ctk.CTkFont(size=14)
        ).pack(pady=10, padx=20, anchor="w")
        
        # Two-column layout
        columns_frame = ctk.CTkFrame(frame)
        columns_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Left column: Indicators
        left_frame = ctk.CTkFrame(columns_frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        ctk.CTkLabel(
            left_frame,
            text="Indicators",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=5)
        
        # Select/Deselect all for indicators
        btn_frame_ind = ctk.CTkFrame(left_frame)
        btn_frame_ind.pack(pady=5, fill="x")
        
        ctk.CTkButton(
            btn_frame_ind,
            text="Select All",
            command=lambda: self.select_all_indicators(True),
            width=80,
            height=25
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            btn_frame_ind,
            text="Deselect All",
            command=lambda: self.select_all_indicators(False),
            width=80,
            height=25
        ).pack(side="left", padx=2)
        
        self.indicators_scroll = ctk.CTkScrollableFrame(left_frame)
        self.indicators_scroll.pack(pady=5, fill="both", expand=True)
        
        # Right column: Experts
        right_frame = ctk.CTkFrame(columns_frame)
        right_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))
        
        ctk.CTkLabel(
            right_frame,
            text="Expert Advisors",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=5)
        
        # Select/Deselect all for experts
        btn_frame_exp = ctk.CTkFrame(right_frame)
        btn_frame_exp.pack(pady=5, fill="x")
        
        ctk.CTkButton(
            btn_frame_exp,
            text="Select All",
            command=lambda: self.select_all_experts(True),
            width=80,
            height=25
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            btn_frame_exp,
            text="Deselect All",
            command=lambda: self.select_all_experts(False),
            width=80,
            height=25
        ).pack(side="left", padx=2)
        
        self.experts_scroll = ctk.CTkScrollableFrame(right_frame)
        self.experts_scroll.pack(pady=5, fill="both", expand=True)
        
        self.indicator_checkboxes = []
        self.expert_checkboxes = []
        
        return frame
    
    def _create_step3(self):
        """Step 3: Import options"""
        frame = ctk.CTkFrame(self.content_frame)
        
        ctk.CTkLabel(
            frame,
            text="Configure import options:",
            font=ctk.CTkFont(size=14)
        ).pack(pady=10, padx=20, anchor="w")
        
        # Conflict resolution
        conflict_frame = ctk.CTkFrame(frame)
        conflict_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            conflict_frame,
            text="Conflict Resolution (if item already exists):",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=5, anchor="w")
        
        self.conflict_var = ctk.StringVar(value="skip")
        
        ctk.CTkRadioButton(
            conflict_frame,
            text="Skip - Do not import duplicates",
            variable=self.conflict_var,
            value="skip"
        ).pack(pady=2, anchor="w", padx=20)
        
        ctk.CTkRadioButton(
            conflict_frame,
            text="Rename - Add '_imported' suffix to duplicates",
            variable=self.conflict_var,
            value="rename"
        ).pack(pady=2, anchor="w", padx=20)
        
        ctk.CTkRadioButton(
            conflict_frame,
            text="Override - Replace existing items",
            variable=self.conflict_var,
            value="override"
        ).pack(pady=2, anchor="w", padx=20)
        
        # Window assignment
        window_frame = ctk.CTkFrame(frame)
        window_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            window_frame,
            text="Window Assignment for Indicators:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=5, anchor="w")
        
        self.window_var = ctk.StringVar(value="keep")
        
        ctk.CTkRadioButton(
            window_frame,
            text="Keep original window numbers",
            variable=self.window_var,
            value="keep"
        ).pack(pady=2, anchor="w", padx=20)
        
        ctk.CTkRadioButton(
            window_frame,
            text="Assign all to main window (window 0)",
            variable=self.window_var,
            value="main"
        ).pack(pady=2, anchor="w", padx=20)
        
        # Custom window selection
        custom_frame = ctk.CTkFrame(window_frame)
        custom_frame.pack(pady=2, anchor="w", padx=20, fill="x")
        
        ctk.CTkRadioButton(
            custom_frame,
            text="Assign all to window:",
            variable=self.window_var,
            value="custom"
        ).pack(side="left")
        
        self.custom_window_entry = ctk.CTkEntry(custom_frame, width=60)
        self.custom_window_entry.pack(side="left", padx=5)
        self.custom_window_entry.insert(0, "0")
        
        return frame
    
    def _create_step4(self):
        """Step 4: Summary and confirmation"""
        frame = ctk.CTkFrame(self.content_frame)
        
        ctk.CTkLabel(
            frame,
            text="Import Summary:",
            font=ctk.CTkFont(size=14)
        ).pack(pady=10, padx=20, anchor="w")
        
        self.summary_text = ctk.CTkTextbox(frame, height=400)
        self.summary_text.pack(pady=10, padx=20, fill="both", expand=True)
        
        return frame
    
    def _show_step(self, step: int):
        """Show specific wizard step"""
        self.current_step = step
        
        # Update header
        step_titles = {
            1: "Step 1: Select Source File",
            2: "Step 2: Select Items to Import",
            3: "Step 3: Configure Options",
            4: "Step 4: Confirm Import"
        }
        self.header_label.configure(text=f"Import from Template - {step_titles[step]}")
        
        # Hide all step frames
        self.step1_frame.pack_forget()
        self.step2_frame.pack_forget()
        self.step3_frame.pack_forget()
        self.step4_frame.pack_forget()
        
        # Show current step
        if step == 1:
            self.step1_frame.pack(in_=self.content_frame, fill="both", expand=True)
            self.back_btn.configure(state="disabled")
            self.next_btn.configure(text="Next →")
        elif step == 2:
            self._populate_step2()
            self.step2_frame.pack(in_=self.content_frame, fill="both", expand=True)
            self.back_btn.configure(state="normal")
            self.next_btn.configure(text="Next →")
        elif step == 3:
            self.step3_frame.pack(in_=self.content_frame, fill="both", expand=True)
            self.back_btn.configure(state="normal")
            self.next_btn.configure(text="Next →")
        elif step == 4:
            self._populate_step4()
            self.step4_frame.pack(in_=self.content_frame, fill="both", expand=True)
            self.back_btn.configure(state="normal")
            self.next_btn.configure(text="Import", fg_color="green")
    
    def browse_file(self):
        """Browse for source template file"""
        filepath = filedialog.askopenfilename(
            title="Select MT4 Template File",
            filetypes=[("Template Files", "*.tpl"), ("All Files", "*.*")]
        )
        
        if filepath:
            self.file_entry.delete(0, "end")
            self.file_entry.insert(0, filepath)
            self.load_source_template(filepath)
    
    def load_source_template(self, filepath: str):
        """Load and parse the source template"""
        try:
            template, encoding = parse_tpl_file(filepath)
            self.source_template = template
            self.source_filepath = filepath
            self.source_encoding = encoding
            
            # Update info
            num_indicators = len(template.get_all_indicators())
            num_experts = len(template.experts)
            num_windows = len(template.windows)
            
            info_text = (f"Template loaded successfully!\n"
                        f"Windows: {num_windows}, Indicators: {num_indicators}, "
                        f"Expert Advisors: {num_experts}")
            
            self.step1_info.configure(text=info_text, text_color="green")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load template:\n{str(e)}")
            self.step1_info.configure(text=f"Error: {str(e)}", text_color="red")
    
    def _populate_step2(self):
        """Populate indicator and expert lists"""
        if not self.source_template:
            return
        
        # Clear existing
        for widget in self.indicators_scroll.winfo_children():
            widget.destroy()
        for widget in self.experts_scroll.winfo_children():
            widget.destroy()
        
        self.indicator_checkboxes = []
        self.expert_checkboxes = []
        
        # Add indicators
        for window_num, indicator in self.source_template.get_all_indicators():
            var = ctk.BooleanVar(value=True)
            expert_name = indicator.expert.name if indicator.expert else "None"
            
            text = f"{indicator.name}\n  Window: {window_num}, Expert: {expert_name}"
            
            cb = ctk.CTkCheckBox(
                self.indicators_scroll,
                text=text,
                variable=var
            )
            cb.pack(pady=5, anchor="w")
            
            self.indicator_checkboxes.append((var, indicator, window_num))
        
        # Add experts
        for expert in self.source_template.experts:
            var = ctk.BooleanVar(value=True)
            
            text = f"{expert.name}\n  Window: {expert.window_num}, Inputs: {len(expert.inputs)}"
            
            cb = ctk.CTkCheckBox(
                self.experts_scroll,
                text=text,
                variable=var
            )
            cb.pack(pady=5, anchor="w")
            
            self.expert_checkboxes.append((var, expert))
    
    def select_all_indicators(self, select: bool):
        """Select or deselect all indicators"""
        for var, _, _ in self.indicator_checkboxes:
            var.set(select)
    
    def select_all_experts(self, select: bool):
        """Select or deselect all experts"""
        for var, _ in self.expert_checkboxes:
            var.set(select)
    
    def _populate_step4(self):
        """Populate summary"""
        self.summary_text.delete("1.0", "end")
        
        # Gather selected items
        self.selected_items = []
        
        # Get window assignment strategy
        window_strategy = self.window_var.get()
        
        # Get selected indicators
        for var, indicator, orig_window in self.indicator_checkboxes:
            if var.get():
                if window_strategy == "keep":
                    target_window = orig_window
                elif window_strategy == "main":
                    target_window = 0
                else:  # custom
                    try:
                        target_window = int(self.custom_window_entry.get())
                    except ValueError:
                        target_window = 0
                
                self.selected_items.append(("indicator", indicator, target_window))
        
        # Get selected experts
        for var, expert in self.expert_checkboxes:
            if var.get():
                self.selected_items.append(("expert", expert, 0))
        
        # Build summary
        summary = f"Source File: {os.path.basename(self.source_filepath)}\n\n"
        summary += f"Conflict Strategy: {self.conflict_var.get().upper()}\n"
        summary += f"Window Assignment: {window_strategy.upper()}\n\n"
        summary += f"Items to Import: {len(self.selected_items)}\n\n"
        
        summary += "=" * 50 + "\n"
        summary += "INDICATORS:\n"
        summary += "=" * 50 + "\n\n"
        
        for item_type, item, target_window in self.selected_items:
            if item_type == "indicator":
                summary += f"  • {item.name}\n"
                summary += f"    Target Window: {target_window}\n"
                if item.expert:
                    summary += f"    Expert Settings: {item.expert.name}\n"
                summary += "\n"
        
        summary += "\n" + "=" * 50 + "\n"
        summary += "EXPERT ADVISORS:\n"
        summary += "=" * 50 + "\n\n"
        
        for item_type, item, _ in self.selected_items:
            if item_type == "expert":
                summary += f"  • {item.name}\n"
                summary += f"    Inputs: {len(item.inputs)}\n"
                summary += "\n"
        
        self.summary_text.insert("1.0", summary)
    
    def next_step(self):
        """Move to next step or perform import"""
        if self.current_step < 4:
            # Validate current step
            if self.current_step == 1:
                if not self.source_template:
                    messagebox.showwarning("Warning", "Please select a source template file.")
                    return
            
            self._show_step(self.current_step + 1)
        else:
            # Perform import
            self.perform_import()
    
    def previous_step(self):
        """Move to previous step"""
        if self.current_step > 1:
            self._show_step(self.current_step - 1)
    
    def perform_import(self):
        """Execute the import"""
        try:
            options = {
                'conflict_strategy': self.conflict_var.get()
            }
            
            stats = self.current_template.merge_multiple(self.selected_items, options)
            
            messagebox.showinfo(
                "Import Complete",
                f"Import completed successfully!\n\n"
                f"Imported: {stats['imported']}\n"
                f"Skipped: {stats['skipped']}\n"
                f"Errors: {stats['errors']}"
            )
            
            # Close dialog
            self.result = True
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Import Error", f"An error occurred during import:\n{str(e)}")
    
    def cancel(self):
        """Cancel and close dialog"""
        self.result = False
        self.destroy()
