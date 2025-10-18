"""
Unit tests for file validation utilities.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock
from fastapi import UploadFile, HTTPException
from utils.file_validator import validate_files, validate_file_type_and_size, get_allowed_file_types_info

class TestFileValidator:
    """Test suite for file validation utilities."""
    
    def test_get_allowed_file_types_info(self):
        """Test getting allowed file types information."""
        info = get_allowed_file_types_info()
        assert isinstance(info, dict)
        assert len(info) > 0
        for ext, details in info.items():
            assert 'max_size_mb' in details
            assert 'max_size_bytes' in details
            assert details['max_size_bytes'] > 0
    
    def test_validate_file_type_and_size_valid_files(self):
        """Test validation of valid files."""
        # Test valid PDF file
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(b'Sample PDF content')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                upload_file = Mock(spec=UploadFile)
                upload_file.filename = 'test.pdf'
                upload_file.file = f
                upload_file.content_type = 'application/pdf'
                
                # Reset file pointer
                f.seek(0)
                
                is_valid, error_message = validate_file_type_and_size(upload_file)
                assert is_valid is True
                assert error_message == ""
        finally:
            os.unlink(tmp_path)
    
    def test_validate_file_type_and_size_invalid_extension(self):
        """Test validation of files with invalid extensions."""
        with tempfile.NamedTemporaryFile(suffix='.exe', delete=False) as tmp:
            tmp.write(b'Sample executable content')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                upload_file = Mock(spec=UploadFile)
                upload_file.filename = 'malicious.exe'
                upload_file.file = f
                upload_file.content_type = 'application/octet-stream'
                
                # Reset file pointer
                f.seek(0)
                
                is_valid, error_message = validate_file_type_and_size(upload_file)
                assert is_valid is False
                assert 'not allowed' in error_message
        finally:
            os.unlink(tmp_path)
    
    def test_validate_file_type_and_size_file_too_large(self):
        """Test validation of files that are too large."""
        # Create a "large" file (larger than the 5MB limit for text files)
        large_content = b'A' * (6 * 1024 * 1024)  # 6MB text file (limit is 5MB)
        
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
            tmp.write(large_content)
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                upload_file = Mock(spec=UploadFile)
                upload_file.filename = 'large.txt'
                upload_file.file = f
                upload_file.content_type = 'text/plain'
                
                # Reset file pointer
                f.seek(0)
                
                is_valid, error_message = validate_file_type_and_size(upload_file)
                assert is_valid is False
                assert 'exceeds maximum allowed size' in error_message
        finally:
            os.unlink(tmp_path)
    
    def test_validate_files_valid_list(self):
        """Test validation of a list of valid files."""
        files = []
        
        # Create a valid PDF file
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(b'Sample PDF content')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                upload_file = Mock(spec=UploadFile)
                upload_file.filename = 'test.pdf'
                upload_file.file = f
                upload_file.content_type = 'application/pdf'
                
                # Reset file pointer
                f.seek(0)
                
                files.append(upload_file)
                # Should not raise an exception
                validate_files(files)
        finally:
            os.unlink(tmp_path)
    
    def test_validate_files_invalid_file_in_list(self):
        """Test validation fails when one file in the list is invalid."""
        files = []
        
        # Create a valid PDF file
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(b'Sample PDF content')
            tmp_path1 = tmp.name
        
        # Create an invalid executable file
        with tempfile.NamedTemporaryFile(suffix='.exe', delete=False) as tmp:
            tmp.write(b'Sample executable content')
            tmp_path2 = tmp.name
        
        try:
            # Add valid file
            with open(tmp_path1, 'rb') as f:
                upload_file1 = Mock(spec=UploadFile)
                upload_file1.filename = 'test.pdf'
                upload_file1.file = f
                upload_file1.content_type = 'application/pdf'
                f.seek(0)
                files.append(upload_file1)
            
            # Add invalid file
            with open(tmp_path2, 'rb') as f:
                upload_file2 = Mock(spec=UploadFile)
                upload_file2.filename = 'malicious.exe'
                upload_file2.file = f
                upload_file2.content_type = 'application/octet-stream'
                f.seek(0)
                files.append(upload_file2)
            
            # Should raise HTTPException
            with pytest.raises(HTTPException) as exc_info:
                validate_files(files)
            
            assert exc_info.value.status_code == 400
            assert 'not allowed' in str(exc_info.value.detail)
        finally:
            os.unlink(tmp_path1)
            os.unlink(tmp_path2)
    
    def test_validate_file_missing_filename(self):
        """Test validation of file with missing filename."""
        upload_file = Mock(spec=UploadFile)
        upload_file.filename = None
        upload_file.file = Mock()
        upload_file.content_type = 'application/pdf'
        
        is_valid, error_message = validate_file_type_and_size(upload_file)
        assert is_valid is False
        assert 'File name is missing' in error_message

if __name__ == "__main__":
    pytest.main([__file__])