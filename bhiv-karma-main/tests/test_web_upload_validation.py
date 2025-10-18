"""
Integration tests for web interface file upload validation.
"""

import pytest
import tempfile
import os
import base64
from unittest.mock import Mock, patch

# Import app and TestClient inside the fixture to avoid import issues
def get_web_app():
    from integration.web_interface import app
    return app

def get_test_client():
    from fastapi.testclient import TestClient
    return TestClient

class TestWebUploadValidation:
    """Integration tests for web interface file upload validation."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web interface."""
        app = get_web_app()
        TestClient = get_test_client()
        return TestClient(app)
    
    @pytest.fixture
    def auth_headers(self):
        """Create basic auth headers for testing."""
        credentials = base64.b64encode(b"admin:secret").decode("ascii")
        return {"Authorization": f"Basic {credentials}"}
    
    def test_upload_valid_pdf_file(self, client, auth_headers):
        """Test uploading a valid PDF file."""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp.write(b'Sample PDF content for testing')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                response = client.post(
                    "/upload",
                    headers=auth_headers,
                    files={"files": ("test.pdf", f, "application/pdf")},
                    data={
                        "agent": "edumentor_agent",
                        "task_description": "Test upload"
                    }
                )
            
            # Should either succeed or fail with API connection error (since MCP bridge may not be running)
            # But should NOT fail with file validation error
            assert response.status_code in [200, 500]
            if response.status_code == 500:
                # If it's a 500 error, it should be due to API connection, not file validation
                error_data = response.json()
                assert "validation" not in error_data.get("error", "").lower()
        finally:
            os.unlink(tmp_path)
    
    def test_upload_invalid_file_type(self, client, auth_headers):
        """Test uploading an invalid file type (.exe)."""
        with tempfile.NamedTemporaryFile(suffix='.exe', delete=False) as tmp:
            tmp.write(b'Sample executable content')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                response = client.post(
                    "/upload",
                    headers=auth_headers,
                    files={"files": ("malicious.exe", f, "application/octet-stream")},
                    data={
                        "agent": "edumentor_agent",
                        "task_description": "Test upload"
                    }
                )
            
            # Should fail with 400 Bad Request due to file validation
            assert response.status_code == 400
            error_data = response.json()
            assert "not allowed" in error_data["detail"].lower()
        finally:
            os.unlink(tmp_path)
    
    def test_upload_file_too_large(self, client, auth_headers):
        """Test uploading a file that is too large."""
        # Create a large file (larger than 5MB limit for text files)
        large_content = b'A' * (6 * 1024 * 1024)  # 6MB
        
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
            tmp.write(large_content)
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                response = client.post(
                    "/upload",
                    headers=auth_headers,
                    files={"files": ("large.txt", f, "text/plain")},
                    data={
                        "agent": "edumentor_agent",
                        "task_description": "Test upload"
                    }
                )
            
            # Should fail with 400 Bad Request due to file size validation
            assert response.status_code == 400
            error_data = response.json()
            assert "exceeds maximum allowed size" in error_data["detail"].lower()
        finally:
            os.unlink(tmp_path)
    
    def test_process_voice_valid_audio(self, client, auth_headers):
        """Test processing valid voice audio file."""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            # Create a simple WAV file header
            tmp.write(b'RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00D\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                response = client.post(
                    "/process_voice",
                    headers=auth_headers,
                    files={"audio": ("test.wav", f, "audio/wav")},
                    data={
                        "persona": "assistant",
                        "language": "en"
                    }
                )
            
            # Should either succeed or fail with processing error (not validation error)
            assert response.status_code in [200, 500]
            if response.status_code == 500:
                # If it's a 500 error, it should be due to processing, not file validation
                error_data = response.json()
                assert "validation" not in error_data.get("error", "").lower()
        finally:
            os.unlink(tmp_path)
    
    def test_process_voice_invalid_file_type(self, client, auth_headers):
        """Test processing invalid file type as voice audio."""
        with tempfile.NamedTemporaryFile(suffix='.exe', delete=False) as tmp:
            tmp.write(b'Sample executable content')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as f:
                response = client.post(
                    "/process_voice",
                    headers=auth_headers,
                    files={"audio": ("malicious.exe", f, "application/octet-stream")},
                    data={
                        "persona": "assistant",
                        "language": "en"
                    }
                )
            
            # Should fail with 400 Bad Request due to file validation
            assert response.status_code == 400
            error_data = response.json()
            assert "not allowed" in error_data["detail"].lower()
        finally:
            os.unlink(tmp_path)

if __name__ == "__main__":
    pytest.main([__file__])