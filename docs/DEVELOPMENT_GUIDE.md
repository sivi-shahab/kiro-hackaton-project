# Development Guide

## 🏗️ Clean Architecture Principles

### Layer Responsibilities

#### 1. Core Layer (Business Logic)
**Location**: `app/core/`

**Entities** (`app/core/entities/`)
- Pure business objects
- No external dependencies
- Contain business rules and validation

```python
# Example: User entity
class User(Entity):
    def __init__(self, username: str, email: str, password_hash: str):
        super().__init__()
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.validate()
    
    def validate(self):
        if not self.username or len(self.username) < 3:
            raise ValidationError("Username must be at least 3 characters")
        if "@" not in self.email:
            raise ValidationError("Invalid email format")
```

**Use Cases** (`app/core/use_cases/`)
- Application-specific business rules
- Orchestrate entities and repositories
- Independent of external concerns

```python
# Example: AuthUseCase
class AuthUseCase:
    def __init__(self, uow: IUnitOfWork, auth_service: IAuthService):
        self.uow = uow
        self.auth_service = auth_service
    
    async def register_user(self, username: str, email: str, password: str) -> User:
        async with self.uow:
            # Business logic here
            existing_user = await self.uow.users.get_by_username(username)
            if existing_user:
                raise DuplicateUserError("Username already exists")
            
            password_hash = self.auth_service.hash_password(password)
            user = User(username, email, password_hash)
            
            created_user = await self.uow.users.create(user)
            await self.uow.commit()
            return created_user
```

**Interfaces** (`app/core/interfaces/`)
- Abstract contracts for external services
- Define what the core needs from infrastructure

```python
# Example: Repository interface
class IUserRepository(ABC):
    @abstractmethod
    async def create(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        pass
```

#### 2. Infrastructure Layer (External Concerns)
**Location**: `app/infrastructure/`

**Repositories** (`app/infrastructure/database/repositories.py`)
- Implement core interfaces
- Handle data persistence
- Convert between entities and database models

```python
class UserRepository(IUserRepository):
    def __init__(self, session: Session):
        self.session = session
    
    async def create(self, user: User) -> User:
        db_user = UserModel(
            username=user.username,
            email=user.email,
            password_hash=user.password_hash
        )
        self.session.add(db_user)
        self.session.flush()
        user.id = db_user.id
        return user
```

**External Services** (`app/infrastructure/external/`)
- Implement external service interfaces
- Handle third-party API calls

```python
class GeminiService(IGeminiService):
    async def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        # Gemini API implementation
        pass
```

#### 3. Presentation Layer (Interface Adapters)
**Location**: `app/presentation/`

**Controllers** (`app/presentation/api/`)
- Handle HTTP requests/responses
- Validate input data
- Call appropriate use cases

```python
class AuthController:
    async def register(self, user_data: UserCreateSchema, auth_use_case: AuthUseCase):
        try:
            user = await auth_use_case.register_user(
                username=user_data.username,
                email=user_data.email,
                password=user_data.password
            )
            return user
        except DuplicateError as e:
            raise HTTPException(status_code=400, detail=str(e))
```

---

## 🔧 Adding New Features

### Step-by-Step Process

#### 1. Define Entity (if needed)
```python
# app/core/entities/__init__.py
class Product(Entity):
    def __init__(self, name: str, price: float, category: str):
        super().__init__()
        self.name = name
        self.price = price
        self.category = category
        self.validate()
    
    def validate(self):
        if self.price < 0:
            raise ValidationError("Price cannot be negative")
```

#### 2. Create Repository Interface
```python
# app/core/interfaces/__init__.py
class IProductRepository(ABC):
    @abstractmethod
    async def create(self, product: Product) -> Product:
        pass
    
    @abstractmethod
    async def get_by_id(self, product_id: int) -> Optional[Product]:
        pass
```

#### 3. Implement Use Case
```python
# app/core/use_cases/__init__.py
class ProductUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow
    
    async def create_product(self, name: str, price: float, category: str) -> Product:
        async with self.uow:
            product = Product(name, price, category)
            created_product = await self.uow.products.create(product)
            await self.uow.commit()
            return created_product
```

#### 4. Create Database Model
```python
# app/infrastructure/database/models.py
class ProductModel(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    category = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
```

#### 5. Implement Repository
```python
# app/infrastructure/database/repositories.py
class ProductRepository(IProductRepository):
    def __init__(self, session: Session):
        self.session = session
    
    async def create(self, product: Product) -> Product:
        db_product = ProductModel(
            name=product.name,
            price=product.price,
            category=product.category
        )
        self.session.add(db_product)
        self.session.flush()
        product.id = db_product.id
        return product
```

#### 6. Create Schemas
```python
# app/presentation/schemas/__init__.py
class ProductCreateSchema(BaseModel):
    name: str
    price: float
    category: str

class ProductResponseSchema(BaseModel):
    id: int
    name: str
    price: float
    category: str
    created_at: datetime
    
    class Config:
        from_attributes = True
```

#### 7. Create Controller
```python
# app/presentation/api/__init__.py
class ProductController:
    def __init__(self):
        self.router = APIRouter(prefix="/products", tags=["Products"])
        self._setup_routes()
    
    def _setup_routes(self):
        self.router.add_api_route("/", self.create_product, methods=["POST"])
    
    async def create_product(
        self, 
        product_data: ProductCreateSchema,
        product_use_case: ProductUseCase = Depends(get_product_use_case)
    ):
        product = await product_use_case.create_product(
            name=product_data.name,
            price=product_data.price,
            category=product_data.category
        )
        return product
```

#### 8. Add Dependencies
```python
# app/infrastructure/dependencies.py
def get_product_use_case() -> ProductUseCase:
    return ProductUseCase(uow=get_unit_of_work())
```

#### 9. Register Controller
```python
# app/main_clean.py
product_controller = ProductController()
app.include_router(product_controller.router)
```

---

## 🧪 Testing Strategy

### Unit Tests (Core Layer)
```python
# tests/core/test_use_cases.py
import pytest
from unittest.mock import AsyncMock
from app.core.use_cases import AuthUseCase
from app.core.entities import User

@pytest.mark.asyncio
async def test_register_user_success():
    # Arrange
    mock_uow = AsyncMock()
    mock_auth_service = AsyncMock()
    mock_uow.users.get_by_username.return_value = None
    mock_auth_service.hash_password.return_value = "hashed_password"
    
    use_case = AuthUseCase(mock_uow, mock_auth_service)
    
    # Act
    result = await use_case.register_user("testuser", "test@example.com", "password")
    
    # Assert
    assert isinstance(result, User)
    assert result.username == "testuser"
    mock_uow.users.create.assert_called_once()
    mock_uow.commit.assert_called_once()
```

### Integration Tests (Infrastructure Layer)
```python
# tests/infrastructure/test_repositories.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.infrastructure.database.models import Base, UserModel
from app.infrastructure.database.repositories import UserRepository
from app.core.entities import User

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.mark.asyncio
async def test_user_repository_create(db_session):
    # Arrange
    repository = UserRepository(db_session)
    user = User("testuser", "test@example.com", "hashed_password")
    
    # Act
    result = await repository.create(user)
    
    # Assert
    assert result.id is not None
    db_user = db_session.query(UserModel).filter(UserModel.username == "testuser").first()
    assert db_user is not None
```

### API Tests (Presentation Layer)
```python
# tests/presentation/test_auth_controller.py
from fastapi.testclient import TestClient
from app.main_clean import app

client = TestClient(app)

def test_register_endpoint():
    response = client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data
```

---

## 🔍 Code Quality Guidelines

### Code Style
```python
# Use Black for formatting
black app/ tests/

# Use isort for imports
isort app/ tests/

# Follow PEP 8
flake8 app/ tests/

# Type hints
def process_user(user: User) -> UserResponse:
    return UserResponse.from_entity(user)
```

### Error Handling
```python
# Custom exceptions
class TalkBotError(Exception):
    """Base exception for TalkBot"""
    pass

class ValidationError(TalkBotError):
    """Validation failed"""
    pass

# Use case error handling
async def create_user(self, data: dict) -> User:
    try:
        user = User(**data)
        return await self.repository.create(user)
    except ValidationError:
        raise
    except Exception as e:
        raise ProcessingError(f"Failed to create user: {str(e)}")
```

### Logging
```python
import logging

logger = logging.getLogger(__name__)

class AuthUseCase:
    async def register_user(self, username: str, email: str, password: str) -> User:
        logger.info(f"Registering new user: {username}")
        
        try:
            # Business logic
            user = await self._create_user(username, email, password)
            logger.info(f"User registered successfully: {user.id}")
            return user
        except Exception as e:
            logger.error(f"Failed to register user {username}: {str(e)}")
            raise
```

---

## 📊 Performance Optimization

### Database Optimization
```python
# Use indexes
class UserModel(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)

# Pagination
async def list_users(self, limit: int = 50, offset: int = 0) -> List[User]:
    query = self.session.query(UserModel).offset(offset).limit(limit)
    return [self._to_entity(user) for user in query.all()]

# Select specific columns
query = self.session.query(UserModel.id, UserModel.username)
```

### Caching Strategy
```python
from functools import lru_cache
import redis

# In-memory caching
@lru_cache(maxsize=128)
def get_user_permissions(user_id: int) -> List[str]:
    # Expensive operation
    return calculate_permissions(user_id)

# Redis caching
class CacheService:
    def __init__(self):
        self.redis = redis.Redis(host='localhost', port=6379, db=0)
    
    async def get_user(self, user_id: int) -> Optional[User]:
        cached = self.redis.get(f"user:{user_id}")
        if cached:
            return User.from_json(cached)
        return None
    
    async def set_user(self, user: User, ttl: int = 3600):
        self.redis.setex(f"user:{user.id}", ttl, user.to_json())
```

### Async Best Practices
```python
# Use async/await properly
async def process_multiple_users(user_ids: List[int]) -> List[User]:
    tasks = [self.get_user(user_id) for user_id in user_ids]
    return await asyncio.gather(*tasks)

# Connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True
)
```

---

## 🔒 Security Best Practices

### Input Validation
```python
from pydantic import BaseModel, validator

class UserCreateSchema(BaseModel):
    username: str
    email: str
    password: str
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters')
        if not v.isalnum():
            raise ValueError('Username must be alphanumeric')
        return v
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
```

### Authentication & Authorization
```python
# JWT token validation
async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Role-based access control
def require_role(required_role: str):
    def decorator(func):
        async def wrapper(*args, current_user: User = Depends(get_current_user), **kwargs):
            if current_user.role != required_role:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator

@require_role("admin")
async def admin_only_endpoint(current_user: User):
    # Admin-only logic
    pass
```

### SQL Injection Prevention
```python
# Use parameterized queries (SQLAlchemy ORM handles this)
users = session.query(User).filter(User.username == username).all()

# Avoid raw SQL, but if needed:
result = session.execute(
    text("SELECT * FROM users WHERE username = :username"),
    {"username": username}
)
```
