import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from main import app, g2p


class TestKoreanG2PAPI:
    """Test suite for Korean G2P API endpoints"""
    
    def setup_method(self):
        """Setup test client for each test"""
        self.client = TestClient(app)
    
    def test_root_endpoint(self):
        """Test the root endpoint returns correct message"""
        response = self.client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Korean G2P API Server"}
    
    def test_g2p_basic_korean_text(self):
        """Test G2P conversion with basic Korean text"""
        response = self.client.get("/g2p", params={"korean": "안녕하세요"})
        assert response.status_code == 200
        data = response.json()
        assert "korean" in data
        assert "phonemes" in data
        assert data["korean"] == "안녕하세요"
        assert isinstance(data["phonemes"], str)
    
    def test_g2p_empty_string(self):
        """Test G2P conversion with empty string"""
        response = self.client.get("/g2p", params={"korean": ""})
        assert response.status_code == 200
        data = response.json()
        assert data["korean"] == ""
        assert data["phonemes"] == ""
    
    def test_g2p_whitespace_only(self):
        """Test G2P conversion with whitespace only"""
        response = self.client.get("/g2p", params={"korean": "   "})
        assert response.status_code == 200
        data = response.json()
        assert data["korean"] == "   "
        assert data["phonemes"] == "   "
    
    def test_g2p_pronunciation_changes(self):
        """Test Korean pronunciation rule changes"""
        test_cases = [
            ("국물", "궁물"),  # ㄱ+ㅁ → ㅇㅁ
            ("입니다", "임니다"),  # ㅂ+ㄴ → ㅁㄴ
            ("밥물", "밤물"),  # ㅂ+ㅁ → ㅁㅁ
            ("한국어", "한구거"),  # 연음 현상
        ]
        
        for korean, expected_phonemes in test_cases:
            response = self.client.get("/g2p", params={"korean": korean})
            assert response.status_code == 200
            data = response.json()
            assert data["korean"] == korean
            assert data["phonemes"] == expected_phonemes
    
    def test_g2p_numbers_and_mixed_content(self):
        """Test G2P conversion with numbers and mixed content"""
        test_cases = [
            ("2024년", "이처니십싸년"),
            ("12시 30분", "열두시 삼십뿐"),
            ("Hello 안녕", "헐로 안녕"),
        ]
        
        for korean, expected_phonemes in test_cases:
            response = self.client.get("/g2p", params={"korean": korean})
            assert response.status_code == 200
            data = response.json()
            assert data["korean"] == korean
            assert data["phonemes"] == expected_phonemes
    
    def test_g2p_missing_parameter(self):
        """Test G2P endpoint without korean parameter"""
        response = self.client.get("/g2p")
        assert response.status_code == 422  # Validation error
    
    def test_g2p_with_special_characters(self):
        """Test G2P conversion with special characters"""
        response = self.client.get("/g2p", params={"korean": "안녕! @#$%"})
        assert response.status_code == 200
        data = response.json()
        assert data["korean"] == "안녕! @#$%"
        assert isinstance(data["phonemes"], str)
    
    @patch('main.g2p')
    def test_g2p_exception_handling(self, mock_g2p):
        """Test exception handling in G2P conversion"""
        mock_g2p.side_effect = Exception("G2P conversion failed")
        
        response = self.client.get("/g2p", params={"korean": "테스트"})
        assert response.status_code == 200
        data = response.json()
        assert "error" in data
        assert data["error"] == "G2P conversion failed"
    
    def test_g2p_long_text(self):
        """Test G2P conversion with long text"""
        long_text = "안녕하세요. 저는 한국어 음성 합성을 위한 G2P 변환 서버입니다. 이 서버는 한국어 텍스트를 음소로 변환합니다."
        response = self.client.get("/g2p", params={"korean": long_text})
        assert response.status_code == 200
        data = response.json()
        assert data["korean"] == long_text
        assert isinstance(data["phonemes"], str)
        assert len(data["phonemes"]) > 0
    
    def test_g2p_unicode_handling(self):
        """Test G2P conversion with various Unicode characters"""
        unicode_text = "한글🇰🇷테스트"
        response = self.client.get("/g2p", params={"korean": unicode_text})
        assert response.status_code == 200
        data = response.json()
        assert data["korean"] == unicode_text
        assert isinstance(data["phonemes"], str)


class TestG2PLibraryIntegration:
    """Test suite for G2P library integration"""
    
    def test_g2p_instance_creation(self):
        """Test that G2P instance is created successfully"""
        assert g2p is not None
        assert hasattr(g2p, '__call__')
    
    def test_g2p_basic_functionality(self):
        """Test basic G2P functionality directly"""
        result = g2p("안녕")
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_g2p_consistency(self):
        """Test that G2P conversion is consistent"""
        text = "테스트"
        result1 = g2p(text)
        result2 = g2p(text)
        assert result1 == result2


class TestAppConfiguration:
    """Test suite for FastAPI app configuration"""
    
    def test_app_title_and_version(self):
        """Test that app has correct title and version"""
        assert app.title == "Korean G2P API"
        assert app.version == "1.0.0"
    
    def test_openapi_schema_generation(self):
        """Test that OpenAPI schema is generated correctly"""
        client = TestClient(app)
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert schema["info"]["title"] == "Korean G2P API"
        assert schema["info"]["version"] == "1.0.0"
    
    def test_docs_endpoint(self):
        """Test that API documentation endpoint is accessible"""
        client = TestClient(app)
        response = client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]


if __name__ == "__main__":
    pytest.main(["-v", __file__])