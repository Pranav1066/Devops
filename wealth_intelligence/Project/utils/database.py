"""
Database utilities for the Wealth Intelligence System.
Manages SQLite database operations for wealth management data.
"""

import sqlite3
import os
from typing import Optional, List, Dict, Any, Tuple
from config import settings
from .logger import setup_logger

logger = setup_logger(__name__)


def get_db_connection() -> sqlite3.Connection:
    """
    Establish and return a database connection with row factory.

    Returns:
        sqlite3.Connection: Active database connection
    """
    try:
        conn = sqlite3.connect(settings.DB_FILE)
        conn.row_factory = sqlite3.Row
        logger.debug(f"Database connection established: {settings.DB_FILE}")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Database connection error: {e}")
        raise


def close_db_connection(connection: sqlite3.Connection) -> None:
    """
    Safely close a database connection.

    Args:
        connection: Database connection to close
    """
    if connection:
        connection.close()
        logger.debug("Database connection closed")


def initialize_wealth_database() -> bool:
    """
    Initialize the wealth management database with required schema.

    Creates tables for:
    - Clients (wealthy individuals and families)
    - Wealth Holdings (assets, real estate, businesses, etc.)
    - Investment Portfolios (stocks, bonds, alternatives)
    - Wealth Goals (legacy, philanthropy, growth targets)
    - Wealth Transactions (acquisitions, dispositions, transfers)
    - Risk Assessments (wealth preservation, concentration risk)
    - Estate Planning (succession, trusts, beneficiaries)

    Returns:
        bool: True if successful, False otherwise
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Clients table - Wealthy individuals and families
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                client_type TEXT DEFAULT 'individual',
                net_worth REAL DEFAULT 0,
                risk_tolerance TEXT DEFAULT 'moderate',
                wealth_tier TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Wealth Holdings - Comprehensive asset tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wealth_holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                asset_category TEXT NOT NULL,
                asset_type TEXT NOT NULL,
                asset_name TEXT,
                quantity REAL,
                acquisition_cost REAL,
                current_value REAL NOT NULL,
                valuation_date DATE,
                liquidity_tier TEXT,
                location TEXT,
                date_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)

        # Investment Portfolios - Traditional investments
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS investment_portfolios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                portfolio_name TEXT NOT NULL,
                portfolio_type TEXT,
                asset_class TEXT NOT NULL,
                symbol TEXT,
                shares REAL,
                cost_basis REAL,
                current_price REAL,
                current_value REAL NOT NULL,
                allocation_percentage REAL,
                date_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)

        # Wealth Goals - Long-term objectives
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wealth_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                goal_name TEXT NOT NULL,
                goal_category TEXT,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0,
                target_date DATE,
                priority TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'active',
                notes TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)

        # Wealth Transactions - Tracking wealth movements
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wealth_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                asset_category TEXT,
                amount REAL NOT NULL,
                description TEXT,
                transaction_date DATE NOT NULL,
                tax_implications TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)

        # Risk Assessments - Wealth risk analysis
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS risk_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                assessment_type TEXT NOT NULL,
                risk_score REAL,
                concentration_risk TEXT,
                liquidity_risk TEXT,
                market_risk TEXT,
                recommendations TEXT,
                assessment_date DATE NOT NULL,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)

        # Estate Planning - Succession and legacy
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estate_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                plan_type TEXT NOT NULL,
                beneficiaries TEXT,
                trust_structures TEXT,
                succession_plan TEXT,
                tax_strategy TEXT,
                charitable_giving TEXT,
                last_updated DATE,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)

        # Wealth Advisors - Professional relationships
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS wealth_advisors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                firm TEXT,
                specialization TEXT,
                email TEXT,
                phone TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Client-Advisor Relationships
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS client_advisors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                advisor_id INTEGER NOT NULL,
                relationship_type TEXT,
                start_date DATE,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (client_id) REFERENCES clients(id),
                FOREIGN KEY (advisor_id) REFERENCES wealth_advisors(id)
            )
        """)

        conn.commit()
        logger.info("Wealth database initialized successfully")
        return True

    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        if conn:
            conn.rollback()
        return False

    finally:
        close_db_connection(conn)


def execute_query(query: str, params: Optional[Tuple] = None) -> List[Dict[str, Any]]:
    """
    Execute a SELECT query and return results as list of dictionaries.

    Args:
        query: SQL SELECT query
        params: Query parameters (optional)

    Returns:
        List of dictionaries containing query results
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        rows = cursor.fetchall()
        results = [dict(row) for row in rows]

        logger.debug(f"Query executed: {len(results)} rows returned")
        return results

    except sqlite3.Error as e:
        logger.error(f"Query execution error: {e}")
        return []

    finally:
        close_db_connection(conn)


def execute_insert(query: str, params: Optional[Tuple] = None) -> Optional[int]:
    """
    Execute an INSERT query and return the last inserted row ID.

    Args:
        query: SQL INSERT query
        params: Query parameters (optional)

    Returns:
        Last inserted row ID or None if failed
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        conn.commit()
        lastrowid = cursor.lastrowid

        logger.debug(f"Insert executed: row ID {lastrowid}")
        return lastrowid

    except sqlite3.Error as e:
        logger.error(f"Insert execution error: {e}")
        if conn:
            conn.rollback()
        return None

    finally:
        close_db_connection(conn)


def execute_update(query: str, params: Optional[Tuple] = None) -> int:
    """
    Execute an UPDATE or DELETE query and return affected rows count.

    Args:
        query: SQL UPDATE/DELETE query
        params: Query parameters (optional)

    Returns:
        Number of affected rows
    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        conn.commit()
        affected_rows = cursor.rowcount

        logger.debug(f"Update executed: {affected_rows} rows affected")
        return affected_rows

    except sqlite3.Error as e:
        logger.error(f"Update execution error: {e}")
        if conn:
            conn.rollback()
        return 0

    finally:
        close_db_connection(conn)
