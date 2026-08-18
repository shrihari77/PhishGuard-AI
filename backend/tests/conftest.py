import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Ensure we use a test database file and do not overwrite development data
TEST_DATABASE_URL = "sqlite:///./test_phishguard.db"

# Set environment variable before importing main app
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from app.main import app
from app.db.session import Base, get_db

# Create test engine
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    # Create the test tables
    Base.metadata.create_all(bind=engine)
    yield
    # Drop the test tables after tests run
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("./test_phishguard.db"):
        try:
            os.remove("./test_phishguard.db")
        except PermissionError:
            pass

@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
