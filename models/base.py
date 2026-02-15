"""
Base configuration for SQLAlchemy ORM
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from config import config

# Create database engine
engine = create_engine(config.database_url, echo=False)

# Create session factory
Session = sessionmaker(bind=engine)

# Create declarative base
Base = declarative_base()

