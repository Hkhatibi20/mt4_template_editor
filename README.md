# MT4 Template Editor

A comprehensive GUI application for editing MetaTrader 4 (MT4) template (.tpl) files with full control over indicators, expert advisors, objects, and windows.

## Features

- ✅ **Load & Save Templates** - Full encoding support (UTF-8, UTF-16, etc.)
- ✅ **Import from Other Templates** - Copy indicators and experts with their settings
- ✅ **View Template Structure** - See all windows, indicators, experts, and objects
- ✅ **Manage Objects** - Bulk clear graphical objects
- ✅ **Automatic Backups** - Auto-backup before saving
- ✅ **Modern UI** - Dark/Light theme support with CustomTkinter
- ✅ **Conflict Resolution** - Skip, rename, or override when importing

## Installation

1. **Install Python** (3.8 or higher recommended)

2. **Install Dependencies**:
   ```bash
   cd mt4_template_editor
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   python main.py
   ```

## Usage Guide

### Opening a Template

1. Click **"Open Template"** button
2. Select your `.tpl` file
3. View the template structure in the tabs

### Importing Indicators/Experts from Another Template

This is the **key feature** that allows you to build template libraries and share configurations:

1. Open your main template first
2. Click **"Import from Template"** (green button)
3. **Step 1**: Select the source template file to import from
4. **Step 2**: Choose which indicators and experts to import (check/uncheck items)
5. **Step 3**: Configure options:
   - **Conflict Resolution**: What to do if item already exists
     - Skip: Don't import duplicates
     - Rename: Add "_imported" suffix
     - Override: Replace existing items
   - **Window Assignment**: Where to place imported indicators
     - Keep original window numbers
     - Assign to main window (0)
     - Assign to custom window number
6. **Step 4**: Review summary and click "Import"

### Saving Changes

- Click **"Save"** to save to current file (creates backup automatically)
- Click **"Save As..."** to save to a new file

### Clearing Objects

Go to the **Objects** tab and click **"Clear All Objects"** to remove all graphical objects (lines, arrows, text, etc.)

## File Structure

```
mt4_template_editor/
├── main.py                    # Application entry point
├── requirements.txt           # Dependencies
├── core/                      # Core functionality
│   ├── tpl_parser.py         # Parse .tpl files
│   ├── tpl_writer.py         # Write .tpl files
│   ├── template_model.py     # Data models
│   ├── encoding_helper.py    # Multi-encoding support
│   └── backup_manager.py     # Auto-backup
└── gui/                       # User interface
    ├── main_window.py        # Main window
    └── dialogs/
        └── import_wizard.py  # Import wizard
```

## Technical Details

### Supported MT4 Version
- MetaTrader 4 Build 1441 (May 23, 2025)
- Should work with other MT4 versions as well

### Template Structure
MT4 templates use a simple hierarchical format:
```
<chart>
  <window>
    <indicator>
      <expert>         # Indicator settings
        <inputs>       # Parameters
      </expert>
      <object>         # Visual objects
      </object>
    </indicator>
  </window>
  <expert>            # Chart-level Expert Advisors
    <inputs>
    </inputs>
  </expert>
</chart>
```

### Data Model

- **Template**: Top-level container (chart properties, windows, experts, objects)
- **Window**: Sub-windows on the chart (main window #0 + indicator windows)
- **Indicator**: Technical indicators with their settings
- **Expert**: Indicator settings OR chart-level Expert Advisors
- **GraphicalObject**: Visual objects (lines, arrows, text, etc.)

### Merge Functionality

The import system uses smart merging:

```python
# Merge indicator to specific window
template.merge_indicator(indicator, window_num=0, conflict_strategy='rename')

# Merge expert advisor
template.merge_expert(expert, conflict_strategy='skip')

# Batch import
template.merge_multiple(items, options={'conflict_strategy': 'override'})
```

## Troubleshooting

### Template Won't Load
- Check file encoding (tool auto-detects UTF-8, UTF-16, etc.)
- Ensure .tpl file is not corrupted
- Try opening in MT4 first to verify

### Edited Template Won't Load in MT4
- Check that backup was created before your edit
- Restore from backup and try again
- Ensure CRLF line endings are preserved (automatically handled)

### Import Not Working
- Ensure both templates are valid
- Check conflict resolution settings
- Verify window numbers are valid

## Keyboard Shortcuts

- `Ctrl+O` - Open template (not implemented yet)
- `Ctrl+S` - Save template (not implemented yet)
- Theme switcher in top right

## FAQ

**Q: Can I add new indicators that don't exist in any template?**  
A: Currently, you can only import/copy from existing templates. Manual creation of indicators will be added in a future version.

**Q: Will this work with MT5?**  
A: No, MT5 uses a completely different template format. This tool is MT4-specific.

**Q: Can I edit indicator parameters?**  
A: The current version shows parameters but doesn't allow editing them directly. Use the import feature to bring in indicators with different settings. Parameter editing will be added in future versions.

**Q: Are my original files safe?**  
A: Yes! The tool creates timestamped backups before saving. Check your template directory for `*_backup_*.tpl` files.

**Q: Can I import multiple times from the same template?**  
A: Yes! Use different conflict resolution strategies each time.

## License

MIT License - Free to use and modify

## Contributing

Contributions welcome! Please open issues for bugs or feature requests.

## Credits

Built with:
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern UI framework
- Python 3.x

---

**Version**: 1.0.0  
**Last Updated**: December 2025
"# mt4_template_editor" 
