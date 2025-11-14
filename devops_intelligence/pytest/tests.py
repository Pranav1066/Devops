"""
Comprehensive Test Suite for DevOps Intelligence System
Tests all major components including agents, database, validation, and workflows.
"""

import pytest
import sys
from pathlib import Path
import json
import tempfile

# Add project directory to path
project_dir = Path(__file__).parent.parent / "Project"
sys.path.insert(0, str(project_dir))

from config import settings
from utils.database import (
    get_db_connection,
    execute_query,
    execute_insert,
    execute_update,
    initialize_devops_database,
)
from utils.validators import (
    validate_email,
    validate_hostname,
    validate_ip_address,
    validate_port,
    validate_url,
    validate_docker_image,
    validate_kubernetes_name,
    validate_project_data,
    validate_infrastructure_data,
    validate_deployment_data,
    validate_numeric_range,
)
from agents.orchestrator import DevOpsOrchestrator
from human_intervention import ApprovalManager, FeedbackHandler


# Fixtures
@pytest.fixture
def temp_db():
    """Create temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    # Set temporary database
    original_db = settings.DB_FILE
    settings.DB_FILE = db_path

    # Initialize database
    initialize_devops_database()

    yield db_path

    # Restore original database
    settings.DB_FILE = original_db

    # Cleanup
    Path(db_path).unlink(missing_ok=True)


@pytest.fixture
def sample_project_data():
    """Sample project data for testing."""
    return {
        "name": "Test Project",
        "description": "A test project",
        "team_name": "Test Team",
        "repository_url": "https://github.com/test/project",
        "tech_stack": "Python, FastAPI, PostgreSQL",
        "infrastructure": [
            {
                "name": "test-cluster",
                "cloud_provider": "AWS",
                "region": "us-east-1",
                "environment": "production",
                "instance_type": "t3.medium",
                "instance_count": 3,
                "cpu_cores": 2,
                "memory_gb": 4,
                "storage_gb": 100,
                "cost_per_month": 150.00,
            }
        ],
        "deployments": [
            {
                "version": "v1.0.0",
                "environment": "production",
                "deployment_strategy": "rolling",
                "status": "success",
                "deployed_by": "test_user",
                "duration_seconds": 300,
                "commit_hash": "abc123",
            }
        ],
    }


# Test Validators
class TestValidators:
    """Test validation utilities."""

    def test_validate_email(self):
        """Test email validation."""
        assert validate_email("user@example.com") == True
        assert validate_email("invalid.email") == False
        assert validate_email("@example.com") == False
        assert validate_email("user@") == False

    def test_validate_hostname(self):
        """Test hostname validation."""
        assert validate_hostname("example.com") == True
        assert validate_hostname("sub.example.com") == True
        assert validate_hostname("localhost") == True
        assert validate_hostname("") == False
        assert validate_hostname("invalid..hostname") == False

    def test_validate_ip_address(self):
        """Test IP address validation."""
        assert validate_ip_address("192.168.1.1") == True
        assert validate_ip_address("10.0.0.1") == True
        assert validate_ip_address("256.1.1.1") == False
        assert validate_ip_address("192.168.1") == False

    def test_validate_port(self):
        """Test port validation."""
        assert validate_port(80) == True
        assert validate_port(8080) == True
        assert validate_port(65535) == True
        assert validate_port(0) == False
        assert validate_port(65536) == False

    def test_validate_url(self):
        """Test URL validation."""
        assert validate_url("https://example.com") == True
        assert validate_url("http://localhost:8080") == True
        assert validate_url("invalid-url") == False

    def test_validate_docker_image(self):
        """Test Docker image validation."""
        assert validate_docker_image("nginx:latest") == True
        assert validate_docker_image("myregistry.com/myapp:v1.0") == True
        assert validate_docker_image("Invalid_Image") == False

    def test_validate_kubernetes_name(self):
        """Test Kubernetes resource name validation."""
        assert validate_kubernetes_name("my-app") == True
        assert validate_kubernetes_name("app.example.com") == True
        assert validate_kubernetes_name("Invalid_Name") == False

    def test_validate_project_data(self):
        """Test project data validation."""
        valid_data = {
            "name": "Test Project",
            "team_name": "Test Team",
            "repository_url": "https://github.com/test/project",
        }
        is_valid, errors = validate_project_data(valid_data)
        assert is_valid == True
        assert len(errors) == 0

        invalid_data = {"name": "Test Project"}
        is_valid, errors = validate_project_data(invalid_data)
        assert is_valid == False
        assert len(errors) > 0

    def test_validate_numeric_range(self):
        """Test numeric range validation."""
        assert validate_numeric_range(5, 0, 10) == True
        assert validate_numeric_range(15, 0, 10) == False
        assert validate_numeric_range(-5, 0, 10) == False


# Test Database Operations
class TestDatabaseOperations:
    """Test database operations."""

    def test_database_initialization(self, temp_db):
        """Test database initialization."""
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]

        expected_tables = [
            "projects",
            "infrastructure",
            "deployments",
            "pipelines",
            "pipeline_runs",
            "incidents",
            "metrics",
            "infrastructure_costs",
            "monitoring_alerts",
            "security_scans",
            "approvals",
            "feedback",
        ]

        for table in expected_tables:
            assert table in tables

        conn.close()

    def test_query_execution(self, temp_db):
        """Test query execution."""
        results = execute_query("SELECT * FROM projects")
        assert isinstance(results, list)
        assert len(results) > 0

    def test_insert_execution(self, temp_db):
        """Test insert execution."""
        query = """
            INSERT INTO projects (name, team_name, repository_url)
            VALUES (?, ?, ?)
        """
        project_id = execute_insert(
            query, ("New Project", "New Team", "https://github.com/test/new")
        )
        assert project_id > 0

    def test_update_execution(self, temp_db):
        """Test update execution."""
        # Insert a project first
        insert_query = """
            INSERT INTO projects (name, team_name)
            VALUES (?, ?)
        """
        project_id = execute_insert(insert_query, ("Update Test", "Test Team"))

        # Update the project
        update_query = "UPDATE projects SET status = ? WHERE id = ?"
        affected = execute_update(update_query, ("inactive", project_id))
        assert affected == 1


# Test Orchestrator
class TestDevOpsOrchestrator:
    """Test DevOps orchestrator."""

    def test_orchestrator_initialization(self):
        """Test orchestrator initialization."""
        orchestrator = DevOpsOrchestrator()
        assert orchestrator.infrastructure_agent is not None
        assert orchestrator.deployment_agent is not None
        assert orchestrator.monitoring_agent is not None
        assert orchestrator.cicd_agent is not None

    def test_format_infrastructure_prompt(self, sample_project_data):
        """Test infrastructure prompt formatting."""
        orchestrator = DevOpsOrchestrator()
        prompt = orchestrator._format_infrastructure_prompt(sample_project_data)
        assert "Test Project" in prompt
        assert "infrastructure" in prompt.lower()

    def test_format_deployment_prompt(self, sample_project_data):
        """Test deployment prompt formatting."""
        orchestrator = DevOpsOrchestrator()
        prompt = orchestrator._format_deployment_prompt(sample_project_data)
        assert "Test Project" in prompt
        assert "deployment" in prompt.lower()


# Test Approval Manager
class TestApprovalManager:
    """Test approval management."""

    def test_submit_approval_request(self, temp_db):
        """Test submitting approval request."""
        manager = ApprovalManager()

        approval_id = manager.submit_approval_request(
            "production_deployment",
            {"version": "v2.0.0", "environment": "production"},
            "test_user",
            "high"
        )

        assert approval_id > 0

    def test_approve_request(self, temp_db):
        """Test approving request."""
        manager = ApprovalManager()

        # Submit request
        approval_id = manager.submit_approval_request(
            "production_deployment",
            {"version": "v2.0.0"},
            "test_user"
        )

        # Approve request
        result = manager.approve_request(approval_id, "reviewer", "Looks good")
        assert result == True

    def test_reject_request(self, temp_db):
        """Test rejecting request."""
        manager = ApprovalManager()

        # Submit request
        approval_id = manager.submit_approval_request(
            "production_deployment",
            {"version": "v2.0.0"},
            "test_user"
        )

        # Reject request
        result = manager.reject_request(approval_id, "reviewer", "Not ready")
        assert result == True

    def test_get_pending_approvals(self, temp_db):
        """Test getting pending approvals."""
        manager = ApprovalManager()

        # Submit request
        manager.submit_approval_request(
            "production_deployment",
            {"version": "v2.0.0"},
            "test_user"
        )

        # Get pending
        pending = manager.get_pending_approvals()
        assert len(pending) > 0


# Test Feedback Handler
class TestFeedbackHandler:
    """Test feedback handling."""

    def test_submit_feedback(self, temp_db):
        """Test submitting feedback."""
        handler = FeedbackHandler()

        feedback_id = handler.submit_feedback(
            "recommendation_quality",
            rating=5,
            comments="Great recommendations!",
            submitted_by="test_user"
        )

        assert feedback_id > 0

    def test_feedback_validation(self, temp_db):
        """Test feedback validation."""
        handler = FeedbackHandler()

        # Invalid feedback type
        with pytest.raises(ValueError):
            handler.submit_feedback("invalid_type")

        # Invalid rating
        with pytest.raises(ValueError):
            handler.submit_feedback("recommendation_quality", rating=10)

    def test_get_feedback_statistics(self, temp_db):
        """Test getting feedback statistics."""
        handler = FeedbackHandler()

        # Submit some feedback
        handler.submit_feedback("recommendation_quality", 5, "Great!", "user1")
        handler.submit_feedback("analysis_accuracy", 4, "Good", "user2")

        stats = handler.get_feedback_statistics()
        assert stats['total_feedback'] > 0
        assert 'average_rating' in stats


# Test DORA Metrics Calculations
class TestDORAMetrics:
    """Test DORA metrics calculations."""

    def test_deployment_frequency_calculation(self, temp_db):
        """Test deployment frequency calculation."""
        query = """
            SELECT COUNT(*) as count
            FROM deployments
            WHERE status = 'success'
            AND deployed_at >= datetime('now', '-7 days')
        """
        result = execute_query(query)
        assert 'count' in result[0]

    def test_change_failure_rate_calculation(self, temp_db):
        """Test change failure rate calculation."""
        query = """
            SELECT
                COUNT(CASE WHEN status = 'failed' THEN 1 END) * 1.0 / COUNT(*) as failure_rate
            FROM deployments
        """
        result = execute_query(query)
        assert 'failure_rate' in result[0]


# Test Infrastructure Cost Analysis
class TestInfrastructureCostAnalysis:
    """Test infrastructure cost analysis."""

    def test_total_cost_calculation(self, temp_db):
        """Test total cost calculation."""
        query = "SELECT SUM(cost_per_month) as total FROM infrastructure"
        result = execute_query(query)
        assert result[0]['total'] > 0

    def test_cost_by_environment(self, temp_db):
        """Test cost breakdown by environment."""
        query = """
            SELECT environment, SUM(cost_per_month) as total
            FROM infrastructure
            GROUP BY environment
        """
        result = execute_query(query)
        assert len(result) > 0


# Test Incident Management
class TestIncidentManagement:
    """Test incident management functionality."""

    def test_mttr_calculation(self, temp_db):
        """Test MTTR calculation."""
        query = """
            SELECT AVG(mttr_minutes) as avg_mttr
            FROM incidents
            WHERE status = 'resolved'
        """
        result = execute_query(query)
        assert 'avg_mttr' in result[0]

    def test_open_incidents_count(self, temp_db):
        """Test open incidents count."""
        query = "SELECT COUNT(*) as count FROM incidents WHERE status = 'open'"
        result = execute_query(query)
        assert 'count' in result[0]


# Performance Tests
class TestPerformance:
    """Test system performance."""

    def test_query_performance(self, temp_db):
        """Test query performance."""
        import time

        start = time.time()
        execute_query("SELECT * FROM projects LIMIT 100")
        duration = time.time() - start

        assert duration < 1.0  # Should complete in less than 1 second


# Integration Tests
class TestIntegration:
    """Test end-to-end integration scenarios."""

    def test_complete_project_analysis_workflow(self, temp_db, sample_project_data):
        """Test complete project analysis workflow."""
        orchestrator = DevOpsOrchestrator()

        # This would normally call the agents, but we'll just test the flow
        prompt = orchestrator._format_infrastructure_prompt(sample_project_data)
        assert len(prompt) > 0

    def test_approval_workflow(self, temp_db):
        """Test complete approval workflow."""
        manager = ApprovalManager()

        # Submit
        approval_id = manager.submit_approval_request(
            "infrastructure_change",
            {"action": "scale_up"},
            "test_user"
        )

        # Check pending
        pending = manager.get_pending_approvals()
        assert len(pending) > 0

        # Approve
        manager.approve_request(approval_id, "reviewer", "Approved")

        # Verify approved
        pending = manager.get_pending_approvals()
        assert all(p['id'] != approval_id for p in pending)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--html=test_report.html", "--self-contained-html"])
