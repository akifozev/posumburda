"""Database Configuration and Session Management"""

import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session, declarative_base
from sqlalchemy.pool import StaticPool
from contextlib import contextmanager

Base = declarative_base()


class Database:
    """Singleton database manager"""
    
    _instance = None
    _engine = None
    _session_factory = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def initialize(self, db_path='data/pos.db'):
        """Initialize database connection"""
        if self._engine is not None:
            return
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Create SQLite engine with proper settings
        self._engine = create_engine(
            f'sqlite:///{db_path}',
            connect_args={
                'check_same_thread': False,
                'timeout': 30
            },
            poolclass=StaticPool,
            echo=False
        )
        
        # Enable foreign keys for SQLite
        @event.listens_for(self._engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
        
        # Create session factory
        self._session_factory = scoped_session(
            sessionmaker(bind=self._engine, expire_on_commit=False)
        )
    
    def create_all(self):
        """Create all tables"""
        Base.metadata.create_all(self._engine)
        self._migrate_schema()
    
    def _migrate_schema(self):
        """Apply lightweight schema updates for existing databases"""
        if self._engine is None:
            return
        
        with self._engine.begin() as conn:
            expense_cols = {row[1] for row in conn.exec_driver_sql("PRAGMA table_info(expenses)").fetchall()}
            if expense_cols and 'paid_to' not in expense_cols:
                conn.exec_driver_sql("ALTER TABLE expenses ADD COLUMN paid_to VARCHAR(200)")
    
    def get_session(self):
        """Get database session"""
        if self._session_factory is None:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self._session_factory()
    
    def remove_session(self):
        """Remove current session"""
        if self._session_factory:
            self._session_factory.remove()
    
    @contextmanager
    def session_scope(self):
        """Provide a transactional scope around operations"""
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    @property
    def engine(self):
        """Get database engine"""
        return self._engine


# Global database instance
db = Database()
