"""
Encoding detection and handling for MT4 template files.
Based on the encoding logic from Mt4ObjectRemoverC.py
"""


def detect_encoding(filepath):
    """
    Detect the encoding of a file by trying multiple encodings.
    
    Args:
        filepath: Path to the file to detect encoding
        
    Returns:
        tuple: (content as string, encoding used)
        
    Raises:
        ValueError: If no supported encoding could decode the file
    """
    # Try reading as binary first
    with open(filepath, 'rb') as file:
        raw_data = file.read()
    
    # Try different encodings in order of likelihood
    encodings = ['utf-8', 'utf-16-le', 'utf-16-be', 'latin-1', 'cp1252', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            content = raw_data.decode(encoding)
            return content, encoding
        except (UnicodeDecodeError, LookupError):
            continue
    
    raise ValueError(f"Could not decode file {filepath} with any supported encoding")


def read_file_with_encoding(filepath):
    """
    Read a file and return its content with detected encoding.
    
    Args:
        filepath: Path to the file to read
        
    Returns:
        tuple: (content as string, encoding used)
    """
    return detect_encoding(filepath)


def write_file_with_encoding(filepath, content, encoding):
    """
    Write content to a file with specified encoding and CRLF line endings.
    
    Args:
        filepath: Path to the file to write
        content: Content to write
        encoding: Encoding to use (e.g., 'utf-8', 'utf-16-le')
    """
    # Ensure CRLF line endings for MT4 compatibility
    content = content.replace('\r\n', '\n').replace('\n', '\r\n')
    
    # Write with binary mode to preserve exact format
    with open(filepath, 'wb') as file:
        file.write(content.encode(encoding))
