from database.db_manager import DatabaseManager

# Initialize Database Manager
db_manager = DatabaseManager()


def get_db():
    """Dependency to get database session."""
    with db_manager.session_scope() as session:
        yield session
