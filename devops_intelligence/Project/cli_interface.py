"""
CLI Interface for DevOps Intelligence System
Interactive command-line interface for DevOps operations.
"""

import sys
from typing import Dict, Any
from agents.orchestrator import DevOpsOrchestrator
from human_intervention import ApprovalManager, FeedbackHandler
from utils.database import execute_query, initialize_devops_database
from utils.logger import get_logger

logger = get_logger(__name__)


class DevOpsCLI:
    """Interactive CLI for DevOps Intelligence System."""

    def __init__(self):
        """Initialize CLI components."""
        self.orchestrator = DevOpsOrchestrator()
        self.approval_manager = ApprovalManager()
        self.feedback_handler = FeedbackHandler()

        logger.info("DevOps CLI initialized")

    def run(self):
        """Run the CLI main loop."""
        self.print_welcome()

        while True:
            try:
                self.print_menu()
                choice = input("\nEnter your choice (1-11): ").strip()

                if choice == "1":
                    self.list_projects()
                elif choice == "2":
                    self.analyze_infrastructure()
                elif choice == "3":
                    self.analyze_deployment()
                elif choice == "4":
                    self.analyze_monitoring()
                elif choice == "5":
                    self.analyze_cicd()
                elif choice == "6":
                    self.comprehensive_review()
                elif choice == "7":
                    self.view_pending_approvals()
                elif choice == "8":
                    self.submit_feedback()
                elif choice == "9":
                    self.view_dora_metrics()
                elif choice == "10":
                    self.initialize_database()
                elif choice == "11":
                    print("\nThank you for using DevOps Intelligence System!")
                    sys.exit(0)
                else:
                    print("\n❌ Invalid choice. Please try again.")

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                sys.exit(0)
            except Exception as e:
                logger.error(f"CLI error: {e}")
                print(f"\n❌ Error: {e}")

            input("\nPress Enter to continue...")

    def print_welcome(self):
        """Print welcome banner."""
        print("\n" + "=" * 70)
        print("  DevOps Intelligence System")
        print("  AI-Powered Infrastructure Optimization & Deployment Strategies")
        print("=" * 70)

    def print_menu(self):
        """Print main menu."""
        print("\n" + "-" * 70)
        print("MAIN MENU")
        print("-" * 70)
        print("  1. List Projects")
        print("  2. Analyze Infrastructure Optimization")
        print("  3. Analyze Deployment Strategy")
        print("  4. Analyze Monitoring & Observability")
        print("  5. Analyze CI/CD Pipeline")
        print("  6. Comprehensive DevOps Review")
        print("  7. View Pending Approvals")
        print("  8. Submit Feedback")
        print("  9. View DORA Metrics")
        print(" 10. Initialize Database")
        print(" 11. Exit")
        print("-" * 70)

    def list_projects(self):
        """List all projects."""
        print("\n" + "=" * 70)
        print("PROJECTS")
        print("=" * 70)

        query = "SELECT * FROM projects ORDER BY created_at DESC"
        projects = execute_query(query)

        if not projects:
            print("\nNo projects found. Initialize the database to create sample projects.")
            return

        for i, project in enumerate(projects, 1):
            print(f"\n{i}. {project['name']}")
            print(f"   Team: {project['team_name']}")
            print(f"   Tech Stack: {project['tech_stack']}")
            print(f"   Status: {project['status']}")

    def analyze_infrastructure(self):
        """Analyze infrastructure optimization."""
        print("\n" + "=" * 70)
        print("INFRASTRUCTURE OPTIMIZATION ANALYSIS")
        print("=" * 70)

        project_id = self._select_project()
        if not project_id:
            return

        print("\n🔄 Analyzing infrastructure... This may take a moment.\n")

        project_data = self._get_project_data(project_id)
        analysis = self.orchestrator.analyze_infrastructure(project_data)

        print("\n" + "=" * 70)
        print("ANALYSIS RESULTS")
        print("=" * 70)
        print(analysis)

    def analyze_deployment(self):
        """Analyze deployment strategy."""
        print("\n" + "=" * 70)
        print("DEPLOYMENT STRATEGY ANALYSIS")
        print("=" * 70)

        project_id = self._select_project()
        if not project_id:
            return

        print("\n🔄 Analyzing deployment strategy... This may take a moment.\n")

        project_data = self._get_project_data(project_id)
        analysis = self.orchestrator.analyze_deployment_strategy(project_data)

        print("\n" + "=" * 70)
        print("ANALYSIS RESULTS")
        print("=" * 70)
        print(analysis)

    def analyze_monitoring(self):
        """Analyze monitoring and observability."""
        print("\n" + "=" * 70)
        print("MONITORING & OBSERVABILITY ANALYSIS")
        print("=" * 70)

        project_id = self._select_project()
        if not project_id:
            return

        print("\n🔄 Analyzing monitoring setup... This may take a moment.\n")

        project_data = self._get_project_data(project_id)
        analysis = self.orchestrator.analyze_monitoring(project_data)

        print("\n" + "=" * 70)
        print("ANALYSIS RESULTS")
        print("=" * 70)
        print(analysis)

    def analyze_cicd(self):
        """Analyze CI/CD pipeline."""
        print("\n" + "=" * 70)
        print("CI/CD PIPELINE OPTIMIZATION ANALYSIS")
        print("=" * 70)

        project_id = self._select_project()
        if not project_id:
            return

        print("\n🔄 Analyzing CI/CD pipeline... This may take a moment.\n")

        project_data = self._get_project_data(project_id)
        analysis = self.orchestrator.analyze_cicd(project_data)

        print("\n" + "=" * 70)
        print("ANALYSIS RESULTS")
        print("=" * 70)
        print(analysis)

    def comprehensive_review(self):
        """Perform comprehensive DevOps review."""
        print("\n" + "=" * 70)
        print("COMPREHENSIVE DEVOPS REVIEW")
        print("=" * 70)

        project_id = self._select_project()
        if not project_id:
            return

        print("\n🔄 Performing comprehensive analysis... This will take several moments.\n")

        project_data = self._get_project_data(project_id)
        results = self.orchestrator.comprehensive_review(project_data)

        for domain, analysis in results.items():
            print("\n" + "=" * 70)
            print(f"{domain.upper()} ANALYSIS")
            print("=" * 70)
            print(analysis)
            print("\n")

    def view_pending_approvals(self):
        """View pending approval requests."""
        print("\n" + "=" * 70)
        print("PENDING APPROVALS")
        print("=" * 70)

        approvals = self.approval_manager.get_pending_approvals()

        if not approvals:
            print("\n✅ No pending approvals.")
            return

        for approval in approvals:
            print(f"\nID: {approval['id']}")
            print(f"Type: {approval['request_type']}")
            print(f"Requested by: {approval['requested_by']}")
            print(f"Requested at: {approval['requested_at']}")
            print(f"Status: {approval['status']}")
            print("-" * 70)

    def submit_feedback(self):
        """Submit user feedback."""
        print("\n" + "=" * 70)
        print("SUBMIT FEEDBACK")
        print("=" * 70)

        print("\nFeedback Types:")
        print("1. Recommendation Quality")
        print("2. Analysis Accuracy")
        print("3. System Performance")
        print("4. Feature Request")
        print("5. Bug Report")
        print("6. General Feedback")

        choice = input("\nSelect feedback type (1-6): ").strip()

        feedback_types = {
            "1": "recommendation_quality",
            "2": "analysis_accuracy",
            "3": "system_performance",
            "4": "feature_request",
            "5": "bug_report",
            "6": "general_feedback",
        }

        feedback_type = feedback_types.get(choice)
        if not feedback_type:
            print("❌ Invalid choice.")
            return

        rating = None
        if feedback_type in ["recommendation_quality", "analysis_accuracy", "system_performance"]:
            rating_input = input("Rating (1-5): ").strip()
            try:
                rating = int(rating_input)
                if rating < 1 or rating > 5:
                    print("❌ Rating must be between 1 and 5.")
                    return
            except ValueError:
                print("❌ Invalid rating.")
                return

        comments = input("Comments (optional): ").strip() or None
        submitted_by = input("Your name (optional, default: anonymous): ").strip() or "anonymous"

        try:
            feedback_id = self.feedback_handler.submit_feedback(
                feedback_type, rating, comments, submitted_by
            )
            print(f"\n✅ Feedback submitted successfully! (ID: {feedback_id})")
        except Exception as e:
            print(f"\n❌ Error submitting feedback: {e}")

    def view_dora_metrics(self):
        """View DORA metrics."""
        print("\n" + "=" * 70)
        print("DORA METRICS (DevOps Research and Assessment)")
        print("=" * 70)

        query = """
            SELECT
                p.name as project_name,
                m.metric_name,
                m.metric_value,
                m.unit
            FROM metrics m
            JOIN projects p ON m.project_id = p.id
            WHERE m.metric_type = 'dora'
            ORDER BY p.name, m.metric_name
        """

        metrics = execute_query(query)

        if not metrics:
            print("\n No DORA metrics available.")
            return

        current_project = None
        for metric in metrics:
            if metric['project_name'] != current_project:
                current_project = metric['project_name']
                print(f"\n{current_project}:")
                print("-" * 70)

            unit = metric['unit'] if metric['unit'] else ""
            print(f"  {metric['metric_name']}: {metric['metric_value']} {unit}")

    def initialize_database(self):
        """Initialize database with schema and sample data."""
        print("\n" + "=" * 70)
        print("DATABASE INITIALIZATION")
        print("=" * 70)

        confirm = input("\nThis will initialize the database with sample data. Continue? (yes/no): ").strip().lower()

        if confirm != "yes":
            print("\n❌ Database initialization cancelled.")
            return

        try:
            initialize_devops_database()
            print("\n✅ Database initialized successfully!")
        except Exception as e:
            print(f"\n❌ Database initialization failed: {e}")

    def _select_project(self) -> int:
        """Select a project from the list."""
        query = "SELECT id, name FROM projects ORDER BY name"
        projects = execute_query(query)

        if not projects:
            print("\n❌ No projects found. Initialize the database first.")
            return None

        print("\nAvailable Projects:")
        for i, project in enumerate(projects, 1):
            print(f"  {i}. {project['name']}")

        while True:
            choice = input(f"\nSelect project (1-{len(projects)}): ").strip()
            try:
                index = int(choice) - 1
                if 0 <= index < len(projects):
                    return projects[index]['id']
                else:
                    print("❌ Invalid selection.")
            except ValueError:
                print("❌ Please enter a number.")

    def _get_project_data(self, project_id: int) -> Dict[str, Any]:
        """Get complete project data for analysis."""
        # Get project
        project_query = "SELECT * FROM projects WHERE id = ?"
        projects = execute_query(project_query, (project_id,))
        project = projects[0] if projects else {}

        # Get infrastructure
        infra_query = "SELECT * FROM infrastructure WHERE project_id = ?"
        infrastructure = execute_query(infra_query, (project_id,))

        # Get deployments
        deploy_query = "SELECT * FROM deployments WHERE project_id = ? ORDER BY deployed_at DESC LIMIT 20"
        deployments = execute_query(deploy_query, (project_id,))

        # Get pipelines
        pipeline_query = "SELECT * FROM pipelines WHERE project_id = ?"
        pipelines = execute_query(pipeline_query, (project_id,))

        # Get metrics
        metrics_query = "SELECT * FROM metrics WHERE project_id = ? ORDER BY timestamp DESC LIMIT 50"
        metrics = execute_query(metrics_query, (project_id,))

        # Get incidents
        incidents_query = "SELECT * FROM incidents WHERE project_id = ? ORDER BY created_at DESC LIMIT 20"
        incidents = execute_query(incidents_query, (project_id,))

        # Get alerts
        alerts_query = "SELECT * FROM monitoring_alerts WHERE project_id = ? AND status = 'active' LIMIT 20"
        alerts = execute_query(alerts_query, (project_id,))

        return {
            **project,
            "infrastructure": infrastructure,
            "deployments": deployments,
            "pipelines": pipelines,
            "metrics": metrics,
            "incidents": incidents,
            "alerts": alerts,
        }


if __name__ == "__main__":
    cli = DevOpsCLI()
    cli.run()
