"""
Backup management for MT4 template files.
"""

import os
import shutil
from datetime import datetime


def create_backup(filepath, max_backups=10):
    """
    Create a timestamped backup of a file.
    
    Args:
        filepath: Path to the file to backup
        max_backups: Maximum number of backups to keep (default: 10)
        
    Returns:
        str: Path to the created backup file
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    
    # Get file info
    directory = os.path.dirname(filepath)
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    
    # Create backup filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"{name}_backup_{timestamp}{ext}"
    backup_path = os.path.join(directory, backup_filename)
    
    # Create backup
    shutil.copy2(filepath, backup_path)
    
    # Clean up old backups if necessary
    cleanup_old_backups(directory, name, ext, max_backups)
    
    return backup_path


def cleanup_old_backups(directory, base_name, extension, max_backups):
    """
    Remove old backup files if there are too many.
    
    Args:
        directory: Directory containing backups
        base_name: Base name of the original file (without extension)
        extension: File extension
        max_backups: Maximum number of backups to keep
    """
    if max_backups <= 0:
        return
    
    # Find all backup files for this base name
    backup_pattern = f"{base_name}_backup_"
    backups = []
    
    try:
        for filename in os.listdir(directory):
            if filename.startswith(backup_pattern) and filename.endswith(extension):
                filepath = os.path.join(directory, filename)
                backups.append((filepath, os.path.getmtime(filepath)))
    except OSError:
        return
    
    # Sort by modification time (oldest first)
    backups.sort(key=lambda x: x[1])
    
    # Remove oldest backups if we exceed the limit
    while len(backups) > max_backups:
        oldest_backup = backups.pop(0)
        try:
            os.remove(oldest_backup[0])
        except OSError:
            pass


def list_backups(filepath):
    """
    List all backup files for a given file.
    
    Args:
        filepath: Path to the original file
        
    Returns:
        list: List of tuples (backup_path, timestamp_string)
    """
    directory = os.path.dirname(filepath)
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    
    backup_pattern = f"{name}_backup_"
    backups = []
    
    try:
        for backup_filename in os.listdir(directory):
            if backup_filename.startswith(backup_pattern) and backup_filename.endswith(ext):
                # Extract timestamp from filename
                timestamp_part = backup_filename.replace(backup_pattern, '').replace(ext, '')
                backup_path = os.path.join(directory, backup_filename)
                backups.append((backup_path, timestamp_part))
    except OSError:
        pass
    
    # Sort by timestamp (newest first)
    backups.sort(key=lambda x: x[1], reverse=True)
    
    return backups
