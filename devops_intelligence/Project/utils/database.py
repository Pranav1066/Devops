"""
Database utility module for DevOps Intelligence System.
Provides SQLite database operations and schema management.
"""

import sqlite3
from typing import List, Dict, Any, Optional
from pathlib import Path
from config import settings
from .logger import get_logger

logger = get_logger(__name__)


def get_db_connection() -> sqlite3.Connection:
    """
    Create and return a database connection.

    Returns:
        SQLite connection with row factory
    """
    db_path = Path(settings.DB_FILE)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def execute_query(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """
    Execute a SELECT query and return results as list of dictionaries.

    Args:
        query: SQL SELECT query
        params: Query parameters

    Returns:
        List of dictionaries representing rows
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        raise
    finally:
        conn.close()


def execute_insert(query: str, params: tuple = ()) -> int:
    """
    Execute an INSERT query and return the last row ID.

    Args:
        query: SQL INSERT query
        params: Query parameters

    Returns:
        Last inserted row ID
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        logger.error(f"Insert execution failed: {e}")
        raise
    finally:
        conn.close()


def execute_update(query: str, params: tuple = ()) -> int:
    """
    Execute an UPDATE or DELETE query and return affected row count.

    Args:
        query: SQL UPDATE or DELETE query
        params: Query parameters

    Returns:
        Number of affected rows
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        conn.rollback()
        logger.error(f"Update execution failed: {e}")
        raise
    finally:
        conn.close()


def close_db_connection(conn: sqlite3.Connection):
    """
    Safely close database connection.

    Args:
        conn: Database connection to close
    """
    if conn:
        conn.close()


def initialize_devops_database():
    """
    Initialize the DevOps Intelligence database with all required tables.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Projects table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                team_name TEXT NOT NULL,
                repository_url TEXT,
                tech_stack TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
        """)

        # Infrastructure table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS infrastructure (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                name TEXT NOT NULL,
                cloud_provider TEXT NOT NULL,
                region TEXT,
                environment TEXT NOT NULL,
                instance_type TEXT,
                instance_count INTEGER DEFAULT 1,
                cpu_cores INTEGER,
                memory_gb INTEGER,
                storage_gb INTEGER,
                cost_per_month REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # Deployments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS deployments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                version TEXT NOT NULL,
                environment TEXT NOT NULL,
                deployment_strategy TEXT DEFAULT 'rolling',
                status TEXT DEFAULT 'pending',
                deployed_by TEXT,
                deployed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                duration_seconds INTEGER,
                rollback_version TEXT,
                commit_hash TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # CI/CD Pipelines table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pipelines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                total_stages INTEGER,
                average_duration_seconds INTEGER,
                success_rate REAL,
                last_run_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # Pipeline Runs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pipeline_id INTEGER NOT NULL,
                run_number INTEGER NOT NULL,
                status TEXT DEFAULT 'running',
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                duration_seconds INTEGER,
                triggered_by TEXT,
                commit_hash TEXT,
                branch TEXT,
                FOREIGN KEY (pipeline_id) REFERENCES pipelines(id)
            )
        """)

        # Incidents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                title TEXT NOT NULL,
                description TEXT,
                severity TEXT NOT NULL,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP,
                mttr_minutes INTEGER,
                root_cause TEXT,
                impacted_services TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # Metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                metric_type TEXT NOT NULL,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                unit TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tags TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # Infrastructure Costs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS infrastructure_costs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                infrastructure_id INTEGER,
                cost_type TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT DEFAULT 'USD',
                billing_period TEXT,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id),
                FOREIGN KEY (infrastructure_id) REFERENCES infrastructure(id)
            )
        """)

        # Monitoring Alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS monitoring_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                infrastructure_id INTEGER,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                threshold_value REAL,
                actual_value REAL,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id),
                FOREIGN KEY (infrastructure_id) REFERENCES infrastructure(id)
            )
        """)

        # Security Scans table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS security_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                scan_type TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                critical_issues INTEGER DEFAULT 0,
                high_issues INTEGER DEFAULT 0,
                medium_issues INTEGER DEFAULT 0,
                low_issues INTEGER DEFAULT 0,
                scan_started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scan_completed_at TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # Approvals table (for human-in-the-loop)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_type TEXT NOT NULL,
                request_data TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                requested_by TEXT,
                requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed_by TEXT,
                reviewed_at TIMESTAMP,
                comments TEXT
            )
        """)

        # Feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                feedback_type TEXT NOT NULL,
                rating INTEGER,
                comments TEXT,
                action_taken TEXT,
                submitted_by TEXT,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        logger.info("Database initialized successfully")

        # Insert sample data
        _insert_sample_data(conn)

    except Exception as e:
        conn.rollback()
        logger.error(f"Database initialization failed: {e}")
        raise
    finally:
        conn.close()


def _insert_sample_data(conn: sqlite3.Connection):
    """Insert sample data for demonstration purposes."""
    cursor = conn.cursor()

    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM projects")
    if cursor.fetchone()[0] > 0:
        logger.info("Sample data already exists, skipping insertion")
        return

    try:
        # Sample projects
        cursor.execute("""
            INSERT INTO projects (name, description, team_name, repository_url, tech_stack, status)
            VALUES
                ('E-Commerce Platform', 'Microservices-based e-commerce platform', 'Platform Team', 'https://github.com/company/ecommerce', 'Node.js, React, PostgreSQL, Redis', 'active'),
                ('Mobile Banking App', 'Secure mobile banking application', 'Banking Team', 'https://github.com/company/banking', 'Java, Spring Boot, MySQL, Kafka', 'active'),
                ('Data Analytics Pipeline', 'Real-time data processing pipeline', 'Data Team', 'https://github.com/company/analytics', 'Python, Apache Spark, MongoDB', 'active')
        """)

        # Sample infrastructure
        cursor.execute("""
            INSERT INTO infrastructure (project_id, name, cloud_provider, region, environment, instance_type, instance_count, cpu_cores, memory_gb, storage_gb, cost_per_month)
            VALUES
                (1, 'ecommerce-prod-cluster', 'AWS', 'us-east-1', 'production', 't3.xlarge', 5, 4, 16, 500, 850.00),
                (1, 'ecommerce-staging-cluster', 'AWS', 'us-east-1', 'staging', 't3.large', 2, 2, 8, 200, 280.00),
                (2, 'banking-prod-cluster', 'Azure', 'eastus', 'production', 'Standard_D4s_v3', 8, 4, 16, 800, 1200.00),
                (3, 'analytics-prod-cluster', 'GCP', 'us-central1', 'production', 'n2-standard-8', 4, 8, 32, 1000, 980.00)
        """)

        # Sample deployments
        cursor.execute("""
            INSERT INTO deployments (project_id, version, environment, deployment_strategy, status, deployed_by, duration_seconds, commit_hash)
            VALUES
                (1, 'v2.5.3', 'production', 'blue-green', 'success', 'john.doe', 450, 'a1b2c3d4'),
                (1, 'v2.5.4', 'production', 'blue-green', 'success', 'jane.smith', 420, 'e5f6g7h8'),
                (2, 'v1.8.2', 'production', 'canary', 'success', 'mike.jones', 600, 'i9j0k1l2'),
                (3, 'v3.1.0', 'production', 'rolling', 'success', 'sarah.williams', 380, 'm3n4o5p6')
        """)

        # Sample pipelines
        cursor.execute("""
            INSERT INTO pipelines (project_id, name, type, status, total_stages, average_duration_seconds, success_rate)
            VALUES
                (1, 'ecommerce-ci-pipeline', 'CI', 'active', 6, 480, 0.94),
                (1, 'ecommerce-cd-pipeline', 'CD', 'active', 4, 320, 0.97),
                (2, 'banking-ci-pipeline', 'CI', 'active', 8, 620, 0.91),
                (3, 'analytics-ci-cd-pipeline', 'CI/CD', 'active', 7, 520, 0.95)
        """)

        # Sample incidents
        cursor.execute("""
            INSERT INTO incidents (project_id, title, description, severity, status, mttr_minutes, root_cause, impacted_services)
            VALUES
                (1, 'Database connection pool exhaustion', 'Production database connections maxed out', 'critical', 'resolved', 45, 'Connection pool size too small for load', 'Payment Service, Order Service'),
                (2, 'API rate limiting triggered', 'Third-party API rate limits exceeded', 'high', 'resolved', 120, 'Missing rate limit backoff logic', 'Transaction Service'),
                (1, 'Cache invalidation issue', 'Stale data served from Redis cache', 'medium', 'resolved', 30, 'Cache TTL misconfiguration', 'Product Catalog')
        """)

        # Sample metrics (DORA metrics)
        cursor.execute("""
            INSERT INTO metrics (project_id, metric_type, metric_name, metric_value, unit)
            VALUES
                (1, 'dora', 'deployment_frequency', 8.5, 'per_week'),
                (1, 'dora', 'lead_time_for_changes', 18.5, 'hours'),
                (1, 'dora', 'mean_time_to_restore', 52, 'minutes'),
                (1, 'dora', 'change_failure_rate', 0.12, 'percentage'),
                (2, 'dora', 'deployment_frequency', 5.2, 'per_week'),
                (2, 'dora', 'lead_time_for_changes', 24.8, 'hours'),
                (3, 'performance', 'cpu_utilization', 68.5, 'percentage'),
                (3, 'performance', 'memory_utilization', 72.3, 'percentage')
        """)

        # Sample security scans
        cursor.execute("""
            INSERT INTO security_scans (project_id, scan_type, status, critical_issues, high_issues, medium_issues, low_issues)
            VALUES
                (1, 'SAST', 'completed', 0, 2, 5, 12),
                (1, 'DAST', 'completed', 0, 1, 3, 8),
                (2, 'dependency-scan', 'completed', 1, 3, 7, 15),
                (3, 'container-scan', 'completed', 0, 0, 4, 10)
        """)

        conn.commit()
        logger.info("Sample data inserted successfully")

    except Exception as e:
        conn.rollback()
        logger.error(f"Failed to insert sample data: {e}")
        raise
