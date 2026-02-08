"""
Database Connection and Session Management
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager

from config.settings import Settings
from .models import Base


class DatabaseManager:
    """Manages database connections and sessions"""

    def __init__(self):
        Settings.ensure_directories()
        self.engine = create_engine(
            f"sqlite:///{Settings.DATABASE_PATH}",
            echo=False,
            connect_args={"check_same_thread": False},
        )
        self.session_factory = sessionmaker(bind=self.engine)
        self.Session = scoped_session(self.session_factory)

    def initialize(self):
        """Create all tables if they don't exist"""
        Base.metadata.create_all(self.engine)

    def get_session(self):
        """Get a new database session"""
        return self.Session()

    @contextmanager
    def session_scope(self):
        """Provide a transactional scope for database operations"""
        session = self.Session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def close(self):
        """Close all sessions"""
        self.Session.remove()
