"""
Database utilities for Financial Intelligence System
"""

import sqlite3
from pathlib import Path
from config import settings
from .logger import setup_logger

logger = setup_logger(__name__)


def get_db_connection():
    """
    Get database connection

    Returns:
        sqlite3 connection object
    """
    try:
        db_path = Path(settings.DB_FILE)
        connection = sqlite3.connect(str(db_path))
        connection.row_factory = sqlite3.Row
        logger.info(f"Connected to database: {db_path}")
        return connection
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        raise


def close_db_connection(connection):
    """
    Close database connection safely

    Args:
        connection: sqlite3 connection object
    """
    if connection:
        connection.close()
        logger.info("Database connection closed")


def initialize_financial_database():
    """
    Initialize financial database with required tables
    """
    connection = get_db_connection()
    try:
        cursor = connection.cursor()

        # Create clients table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create portfolio holdings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS portfolio_holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                asset_type TEXT NOT NULL,
                symbol TEXT,
                quantity REAL,
                current_price REAL,
                purchase_price REAL,
                purchase_date DATE,
                current_value REAL,
                date_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(client_id) REFERENCES clients(id)
            )
        """)

        # Create financial goals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS financial_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                goal_name TEXT NOT NULL,
                target_amount REAL,
                current_amount REAL,
                target_date DATE,
                goal_type TEXT,
                priority INTEGER,
                status TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(client_id) REFERENCES clients(id)
            )
        """)

        # Create transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL,
                category TEXT,
                description TEXT,
                transaction_date DATE,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(client_id) REFERENCES clients(id)
            )
        """)

        # Create assessment results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                assessment_type TEXT NOT NULL,
                results TEXT,
                recommendations TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(client_id) REFERENCES clients(id)
            )
        """)

        connection.commit()
        logger.info("Financial database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        connection.rollback()
        raise
    finally:
        close_db_connection(connection)


def execute_query(query: str, params: tuple = None):
    """
    Execute a database query

    Args:
        query: SQL query string
        params: Query parameters

    Returns:
        Query results
    """
    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        if params:
            result = cursor.execute(query, params).fetchall()
        else:
            result = cursor.execute(query).fetchall()
        connection.commit()
        return result
    except Exception as e:
        logger.error(f"Query execution error: {e}")
        connection.rollback()
        raise
    finally:
        close_db_connection(connection)


def execute_insert(query: str, params: tuple = None):
    """
    Execute an insert query and return the inserted ID

    Args:
        query: SQL insert query
        params: Query parameters

    Returns:
        Last inserted row ID
    """
    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        connection.commit()
        return cursor.lastrowid
    except Exception as e:
        logger.error(f"Insert execution error: {e}")
        connection.rollback()
        raise
    finally:
        close_db_connection(connection)
