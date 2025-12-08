"""
MT4 Template Editor
A comprehensive GUI application for editing MetaTrader 4 template files.

Features:
- Load and edit .tpl files with full encoding support
- Import indicators and experts from other templates
- Manage windows, indicators, expert advisors, and objects
- Automatic backup before saving
- Modern dark/light theme interface

Author: MT4 Template Editor Team
Version: 1.0.0
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import start_gui


def main():
    """Main application entry point"""
    try:
        start_gui()
    except KeyboardInterrupt:
        print("\nApplication closed by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
