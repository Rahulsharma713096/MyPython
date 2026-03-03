from pytest import fixture
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import database
import models  # noqa: F401  (import to register models with database.Base)

# Use an in-memory SQLite database for tests
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine)

# Create tables using the same Base that models use (use getattr to satisfy
# static type checkers that may not see metadata on the Base object)
getattr(database.Base, "metadata").create_all(bind=engine)


@fixture()
def db():
    """Create a SQLAlchemy session for a test and ensure cleanup."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
