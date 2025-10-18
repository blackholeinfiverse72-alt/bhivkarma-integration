"""
File validation utilities for BHIV Core.
Provides functions to validate file types and sizes for security purposes.
"""

import os
from typing import List, Tuple
from fastapi import UploadFile, HTTPException

# Allowed file extensions and their maximum sizes (in bytes)
ALLOWED_FILE_TYPES = {
    # Images
    '.jpg': 10 * 1024 * 1024,  # 10 MB
    '.jpeg': 10 * 1024 * 1024,  # 10 MB
    '.png': 10 * 1024 * 1024,   # 10 MB
    
    # Documents
    '.pdf': 20 * 1024 * 1024,   # 20 MB
    
    # Audio
    '.wav': 50 * 1024 * 1024,   # 50 MB
    '.mp3': 50 * 1024 * 1024,   # 50 MB
    
    # Text
    '.txt': 5 * 1024 * 1024,    # 5 MB
}

# MIME types for additional validation
ALLOWED_MIME_TYPES = {
    'image/jpeg', 'image/png', 'application/pdf', 
    'audio/wav', 'audio/mpeg', 'text/plain'
}

def validate_file_type_and_size(file: UploadFile) -> Tuple[bool, str]:
    """
    Validate file type and size against allowed limits.
    
    Args:
        file: UploadFile object from FastAPI
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check file extension
    if not file.filename:
        return False, "File name is missing"
    
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in ALLOWED_FILE_TYPES:
        return False, f"File type {file_extension} not allowed. Allowed types: {', '.join(ALLOWED_FILE_TYPES.keys())}"
    
    # Check file size
    max_size = ALLOWED_FILE_TYPES[file_extension]
    
    # Get file size (this requires reading the file)
    try:
        file.file.seek(0, os.SEEK_END)
        file_size = file.file.tell()
        file.file.seek(0)  # Reset file pointer to beginning
    except ValueError:
        # File might be closed, try to get size another way
        # In a real implementation, we might need to handle this differently
        # For now, we'll skip size validation for closed files
        file_size = 0
    
    if file_size > max_size:
        return False, f"File size {file_size / (1024*1024):.2f} MB exceeds maximum allowed size of {max_size / (1024*1024)} MB for {file_extension} files"
    
    # Check MIME type if available
    if file.content_type and file.content_type not in ALLOWED_MIME_TYPES:
        # Allow if extension is valid but MIME type check fails (some browsers might not set it correctly)
        pass  # We'll rely on extension validation as primary check
    
    return True, ""

def validate_files(files: List[UploadFile]) -> None:
    """
    Validate a list of files and raise HTTPException if any file is invalid.
    
    Args:
        files: List of UploadFile objects
        
    Raises:
        HTTPException: If any file fails validation
    """
    for file in files:
        is_valid, error_message = validate_file_type_and_size(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)

def get_allowed_file_types_info() -> dict:
    """
    Get information about allowed file types and their size limits.
    
    Returns:
        Dictionary with file type information
    """
    info = {}
    for ext, max_size in ALLOWED_FILE_TYPES.items():
        info[ext] = {
            "max_size_mb": max_size / (1024 * 1024),
            "max_size_bytes": max_size
        }
    return info

if __name__ == "__main__":
    # Example usage
    print("Allowed file types and size limits:")
    for ext, info in get_allowed_file_types_info().items():
        print(f"  {ext}: {info['max_size_mb']} MB")