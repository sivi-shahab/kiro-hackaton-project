# Testing Guide

## 🧪 Testing Strategy Overview

TalkBot Clean Architecture menggunakan strategi testing berlapis yang mengikuti prinsip Clean Architecture:

1. **Unit Tests** - Core business logic (entities, use cases)
2. **Integration Tests** - Infrastructure layer (repositories, external services)
3. **API Tests** - Presentation layer (controllers, endpoints)
4. **End-to-End Tests** - Complete user workflows

---

## 🏗️ Test Structure

### Directory Organization
```
tests/
├── unit/                   # Unit tests (core layer)
│   ├── entities/          # Entity tests
│   ├── use_cases/         # Use case tests
│   └── test_*.py
├── integration/           # Integration tests (infrastructure)
│   ├── repositories/      # Repository tests
│   ├── external/          # External service tests
│   └── test_*.py
├── api/                   # API tests (presentation)
│   ├── test_auth.py
│   ├── test_customers.py
│   └── test_*.py
├── e2e/                   # End-to-end tests
│   └── test_workflows.py
├── fixtures/              # Test data and fixtures
├── conftest.py           # Pytest configuration
└── requirements-test.txt  # Test dependencies
```

### Test Dependencies
```txt
# requirements-test.txt
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
pytest-mock==3.12.0
httpx==0.25.2
factory-boy==3.3.0
faker==20.1.0
```

---

## 🔬 Unit Tests (Core Layer)

### Testing Entities
```python
# tests/unit/entities/test_user.py
import pytest
from app.core.entities import User
from app.shared.exceptions import ValidationError

class TestUser:
    def test_create_valid_user(self):
        # Arrange & Act
        user = User(
            username="testuser",
            email="test@example.com",
            password_hash="hashed_password",
            full_name="Test User"
        )
        
        # Assert
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.is_active is True
        assert user.role == "user"
    
    def test_invalid_username_raises_error(self):
        # Arrange & Act & Assert
        with pytest.raises(ValidationError, match="Username must be at least 3 characters"):
            User(
                username="ab",
                email="test@example.com",
                password_hash="hashed_password"
            )
    
    def test_invalid_email_raises_error(self):
        with pytest.raises(ValidationError, match="Invalid email format"):
            User(
                username="testuser",
                email="invalid-email",
                password_hash="hashed_password"
            )
```

### Testing Use Cases
```python
# tests/unit/use_cases/test_auth_use_case.py
import pytest
from unittest.mock import AsyncMock, Mock
from app.core.use_cases import AuthUseCase
from app.core.entities import User
from app.shared.exceptions import DuplicateUserError, InvalidCredentialsError

class TestAuthUseCase:
    @pytest.fixture
    def mock_uow(self):
        uow = AsyncMock()
        uow.__aenter__ = AsyncMock(return_value=uow)
        uow.__aexit__ = AsyncMock(return_value=None)
        return uow
    
    @pytest.fixture
    def mock_auth_service(self):
        return Mock()
    
    @pytest.fixture
    def auth_use_case(self, mock_uow, mock_auth_service):
        return AuthUseCase(mock_uow, mock_auth_service)
    
    @pytest.mark.asyncio
    async def test_register_user_success(self, auth_use_case, mock_uow, mock_auth_service):
        # Arrange
        mock_uow.users.get_by_username.return_value = None
        mock_uow.users.get_by_email.return_value = None
        mock_auth_service.hash_password.return_value = "hashed_password"
        
        expected_user = User("testuser", "test@example.com", "hashed_password")
        mock_uow.users.create.return_value = expected_user
        
        # Act
        result = await auth_use_case.register_user(
            username="testuser",
            email="test@example.com",
            password="password123"
        )
        
        # Assert
        assert result.username == "testuser"
        assert result.email == "test@example.com"
        mock_uow.users.get_by_username.assert_called_once_with("testuser")
        mock_uow.users.get_by_email.assert_called_once_with("test@example.com")
        mock_auth_service.hash_password.assert_called_once_with("password123")
        mock_uow.users.create.assert_called_once()
        mock_uow.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_register_user_duplicate_username(self, auth_use_case, mock_uow):
        # Arrange
        existing_user = User("testuser", "existing@example.com", "hash")
        mock_uow.users.get_by_username.return_value = existing_user
        
        # Act & Assert
        with pytest.raises(DuplicateUserError, match="Username 'testuser' already exists"):
            await auth_use_case.register_user(
                username="testuser",
                email="test@example.com",
                password="password123"
            )
    
    @pytest.mark.asyncio
    async def test_login_user_success(self, auth_use_case, mock_uow, mock_auth_service):
        # Arrange
        user = User("testuser", "test@example.com", "hashed_password")
        user.id = 1
        mock_auth_service.authenticate_user.return_value = user
        mock_auth_service.create_access_token.return_value = "jwt_token"
        
        # Act
        result = await auth_use_case.login_user("testuser", "password123")
        
        # Assert
        assert result["access_token"] == "jwt_token"
        assert result["token_type"] == "bearer"
        assert result["user"] == user
    
    @pytest.mark.asyncio
    async def test_login_user_invalid_credentials(self, auth_use_case, mock_auth_service):
        # Arrange
        mock_auth_service.authenticate_user.return_value = None
        
        # Act & Assert
        with pytest.raises(InvalidCredentialsError, match="Invalid username or password"):
            await auth_use_case.login_user("testuser", "wrong_password")
```

---

## 🔗 Integration Tests (Infrastructure Layer)

### Testing Repositories
```python
# tests/integration/repositories/test_user_repository.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.infrastructure.database.models import Base, UserModel
from app.infrastructure.database.repositories import UserRepository
from app.core.entities import User

class TestUserRepository:
    @pytest.fixture
    def db_session(self):
        # Create in-memory SQLite database
        engine = create_engine("sqlite:///:memory:", echo=False)
        Base.metadata.create_all(engine)
        
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        yield session
        
        session.close()
    
    @pytest.fixture
    def user_repository(self, db_session):
        return UserRepository(db_session)
    
    @pytest.mark.asyncio
    async def test_create_user(self, user_repository, db_session):
        # Arrange
        user = User("testuser", "test@example.com", "hashed_password")
        
        # Act
        result = await user_repository.create(user)
        
        # Assert
        assert result.id is not None
        assert result.username == "testuser"
        
        # Verify in database
        db_user = db_session.query(UserModel).filter(
            UserModel.username == "testuser"
        ).first()
        assert db_user is not None
        assert db_user.email == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_get_by_username(self, user_repository, db_session):
        # Arrange
        db_user = UserModel(
            username="testuser",
            email="test@example.com",
            password_hash="hashed_password"
        )
        db_session.add(db_user)
        db_session.commit()
        
        # Act
        result = await user_repository.get_by_username("testuser")
        
        # Assert
        assert result is not None
        assert result.username == "testuser"
        assert result.email == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_get_by_username_not_found(self, user_repository):
        # Act
        result = await user_repository.get_by_username("nonexistent")
        
        # Assert
        assert result is None
```

### Testing External Services
```python
# tests/integration/external/test_gemini_service.py
import pytest
from unittest.mock import patch, AsyncMock
from app.infrastructure.external import GeminiService
from app.shared.exceptions import GeminiServiceError

class TestGeminiService:
    @pytest.fixture
    def gemini_service(self):
        return GeminiService()
    
    @pytest.mark.asyncio
    @patch('app.infrastructure.external.asyncio.sleep')
    async def test_transcribe_audio_success(self, mock_sleep, gemini_service):
        # Arrange
        mock_sleep.return_value = None
        
        # Act
        result = await gemini_service.transcribe_audio("test_audio.wav", "banking context")
        
        # Assert
        assert result["success"] is True
        assert "transcription" in result
        assert result["model"] == "gemini-1.5-pro"
        assert result["context_used"] is True
    
    @pytest.mark.asyncio
    async def test_enhance_transcription_with_banking_context(self, gemini_service):
        # Arrange
        original_text = "saya mau buka rekeking baru"
        context = "banking terminology context"
        
        # Act
        result = await gemini_service.enhance_transcription(original_text, context)
        
        # Assert
        assert result["success"] is True
        assert "rekening" in result["enhanced_text"]  # Should correct "rekeking"
        assert len(result["corrections"]) > 0
    
    @pytest.mark.asyncio
    async def test_check_compliance_high_risk(self, gemini_service):
        # Arrange
        text = "investasi dengan return tinggi dan profit pasti"
        
        # Act
        result = await gemini_service.check_compliance(text)
        
        # Assert
        assert result["success"] is True
        assert result["compliance_score"] < 80  # Should be flagged as risky
        assert result["risk_level"] in ["medium", "high"]
        assert len(result["issues"]) > 0
```

---

## 🌐 API Tests (Presentation Layer)

### Testing Controllers
```python
# tests/api/test_auth_controller.py
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main_clean import app

class TestAuthController:
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    @pytest.fixture
    def mock_auth_use_case(self):
        return AsyncMock()
    
    def test_register_success(self, client):
        # Arrange
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123",
            "full_name": "Test User"
        }
        
        # Act
        response = client.post("/auth/register", json=user_data)
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert "id" in data
        assert "password" not in data  # Should not return password
    
    def test_register_invalid_data(self, client):
        # Arrange
        invalid_data = {
            "username": "ab",  # Too short
            "email": "invalid-email",  # Invalid format
            "password": "123"  # Too short
        }
        
        # Act
        response = client.post("/auth/register", json=invalid_data)
        
        # Assert
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data
    
    def test_login_success(self, client):
        # First register a user
        client.post("/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        })
        
        # Then login
        response = client.post("/auth/login", json={
            "username": "testuser",
            "password": "password123"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
    
    def test_login_invalid_credentials(self, client):
        response = client.post("/auth/login", json={
            "username": "nonexistent",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    def test_get_current_user_with_valid_token(self, client):
        # Register and login to get token
        client.post("/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/auth/login", json={
            "username": "testuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Use token to get user info
        response = client.get("/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
    
    def test_get_current_user_without_token(self, client):
        response = client.get("/auth/me")
        
        assert response.status_code == 403  # Forbidden
    
    def test_get_current_user_with_invalid_token(self, client):
        response = client.get("/auth/me", headers={
            "Authorization": "Bearer invalid_token"
        })
        
        assert response.status_code == 401  # Unauthorized
```

### Testing Audio Processing Endpoints
```python
# tests/api/test_audio_processing.py
import pytest
import base64
from fastapi.testclient import TestClient
from app.main_clean import app

class TestAudioProcessingController:
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    @pytest.fixture
    def auth_headers(self, client):
        # Register and login to get auth token
        client.post("/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        })
        
        login_response = client.post("/auth/login", json={
            "username": "testuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        return {"Authorization": f"Bearer {token}"}
    
    def test_upload_audio_success(self, client, auth_headers):
        # Arrange
        sample_audio = b"fake_audio_data"
        audio_base64 = base64.b64encode(sample_audio).decode()
        
        upload_data = {
            "filename": "test_recording.wav",
            "audio_base64": audio_base64,
            "metadata": {"customer_id": 1}
        }
        
        # Act
        response = client.post(
            "/audio-processing/upload",
            json=upload_data,
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["filename"] == "test_recording.wav"
        assert data["status"] == "uploaded"
        assert "id" in data
    
    def test_upload_audio_invalid_format(self, client, auth_headers):
        upload_data = {
            "filename": "test_recording.txt",  # Invalid format
            "audio_base64": "invalid_base64",
            "metadata": {}
        }
        
        response = client.post(
            "/audio-processing/upload",
            json=upload_data,
            headers=auth_headers
        )
        
        assert response.status_code == 422
    
    def test_get_processing_jobs(self, client, auth_headers):
        response = client.get("/audio-processing/jobs", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_processing_job_by_id(self, client, auth_headers):
        response = client.get("/audio-processing/jobs/1", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "status" in data
```

---

## 🔄 End-to-End Tests

### Complete User Workflows
```python
# tests/e2e/test_workflows.py
import pytest
from fastapi.testclient import TestClient
from app.main_clean import app

class TestCompleteWorkflows:
    @pytest.fixture
    def client(self):
        return TestClient(app)
    
    def test_complete_user_registration_and_audio_processing_workflow(self, client):
        """Test complete workflow from user registration to audio processing"""
        
        # Step 1: Register user
        register_response = client.post("/auth/register", json={
            "username": "workflowuser",
            "email": "workflow@example.com",
            "password": "password123",
            "full_name": "Workflow User"
        })
        assert register_response.status_code == 201
        user_data = register_response.json()
        
        # Step 2: Login
        login_response = client.post("/auth/login", json={
            "username": "workflowuser",
            "password": "password123"
        })
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Step 3: Create customer
        customer_response = client.post("/customers/", json={
            "name": "Test Customer",
            "email": "customer@example.com",
            "phone": "+628123456789",
            "customer_type": "individual"
        }, headers=headers)
        assert customer_response.status_code == 201
        customer_data = customer_response.json()
        
        # Step 4: Schedule voice call
        from datetime import datetime, timedelta
        future_time = (datetime.now() + timedelta(hours=1)).isoformat()
        
        call_response = client.post("/voice-call/schedule", json={
            "phone_number": "+628123456789",
            "scheduled_time": future_time,
            "customer_name": "Test Customer",
            "call_type": "reminder"
        }, headers=headers)
        assert call_response.status_code == 201
        call_data = call_response.json()
        
        # Step 5: Upload audio for processing
        import base64
        sample_audio = b"fake_audio_data_for_workflow_test"
        audio_base64 = base64.b64encode(sample_audio).decode()
        
        audio_response = client.post("/audio-processing/upload", json={
            "filename": "workflow_test.wav",
            "audio_base64": audio_base64,
            "metadata": {
                "customer_id": customer_data["id"],
                "call_id": call_data["id"]
            }
        }, headers=headers)
        assert audio_response.status_code == 201
        audio_data = audio_response.json()
        
        # Step 6: Verify all data is connected
        assert customer_data["customer_code"].startswith("CUST")
        assert call_data["phone_number"] == customer_data.get("phone", "+628123456789")
        assert audio_data["filename"] == "workflow_test.wav"
        
        # Step 7: Check user can access their data
        user_info_response = client.get("/auth/me", headers=headers)
        assert user_info_response.status_code == 200
        assert user_info_response.json()["username"] == "workflowuser"
```

---

## 🏃‍♂️ Running Tests

### Basic Test Execution
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_auth_use_case.py

# Run specific test method
pytest tests/unit/test_auth_use_case.py::TestAuthUseCase::test_register_user_success

# Run tests by marker
pytest -m "unit"
pytest -m "integration"
pytest -m "api"
```

### Coverage Reports
```bash
# Run tests with coverage
pytest --cov=app tests/

# Generate HTML coverage report
pytest --cov=app --cov-report=html tests/

# Coverage with missing lines
pytest --cov=app --cov-report=term-missing tests/

# Set minimum coverage threshold
pytest --cov=app --cov-fail-under=80 tests/
```

### Parallel Test Execution
```bash
# Install pytest-xdist
pip install pytest-xdist

# Run tests in parallel
pytest -n auto

# Run with specific number of workers
pytest -n 4
```

---

## 📊 Test Configuration

### pytest.ini
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --strict-markers
    --disable-warnings
    --tb=short
markers =
    unit: Unit tests (core layer)
    integration: Integration tests (infrastructure layer)
    api: API tests (presentation layer)
    e2e: End-to-end tests
    slow: Slow running tests
```

### conftest.py
```python
# tests/conftest.py
import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main_clean import app
from app.infrastructure.database.models import Base

# Test database setup
TEST_DATABASE_URL = "sqlite:///./test.db"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def db_session():
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def client():
    """Create a test client for API testing."""
    return TestClient(app)

@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User"
    }
```

---

## 🎯 Test Best Practices

### Test Naming
```python
# Good: Descriptive test names
def test_register_user_with_valid_data_returns_user_entity():
    pass

def test_register_user_with_duplicate_username_raises_duplicate_error():
    pass

# Bad: Vague test names
def test_register():
    pass

def test_error():
    pass
```

### Test Structure (AAA Pattern)
```python
def test_example():
    # Arrange - Set up test data and conditions
    user_data = {"username": "test", "email": "test@example.com"}
    mock_repository = Mock()
    
    # Act - Execute the code being tested
    result = create_user(user_data, mock_repository)
    
    # Assert - Verify the results
    assert result.username == "test"
    mock_repository.create.assert_called_once()
```

### Mocking Guidelines
```python
# Mock external dependencies, not the code under test
@patch('app.infrastructure.external.GeminiService')
def test_audio_processing_with_mocked_gemini(mock_gemini):
    # Test audio processing logic without calling real Gemini API
    pass

# Use dependency injection for easier testing
def test_use_case_with_injected_dependencies():
    mock_repo = Mock()
    use_case = AuthUseCase(mock_repo, mock_auth_service)
    # Test use case logic with controlled dependencies
```

### Test Data Management
```python
# Use factories for consistent test data
import factory
from app.core.entities import User

class UserFactory(factory.Factory):
    class Meta:
        model = User
    
    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    password_hash = "hashed_password"
    full_name = factory.Faker("name")

# Use in tests
def test_with_factory():
    user = UserFactory()
    assert user.username.startswith("user")
```
