"""
Streamlit Web Interface for DevOps Intelligence System
Interactive web dashboard for DevOps operations and analytics.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

from config import settings
from agents.orchestrator import DevOpsOrchestrator
from human_intervention import ApprovalManager, FeedbackHandler
from utils.database import execute_query, initialize_devops_database
from utils.logger import get_logger

logger = get_logger(__name__)

# Page configuration
st.set_page_config(
    page_title="DevOps Intelligence System",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize components
@st.cache_resource
def get_orchestrator():
    return DevOpsOrchestrator()

@st.cache_resource
def get_approval_manager():
    return ApprovalManager()

@st.cache_resource
def get_feedback_handler():
    return FeedbackHandler()

orchestrator = get_orchestrator()
approval_manager = get_approval_manager()
feedback_handler = get_feedback_handler()


# Sidebar navigation
st.sidebar.title("🚀 DevOps Intelligence")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Infrastructure Analysis",
        "Deployment Strategy",
        "Monitoring & Observability",
        "CI/CD Optimization",
        "Comprehensive Review",
        "Approvals",
        "Feedback",
        "Settings"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(f"**Version:** {settings.APP_VERSION}")


# Helper functions
@st.cache_data(ttl=60)
def load_projects():
    """Load all projects."""
    query = "SELECT * FROM projects ORDER BY created_at DESC"
    return execute_query(query)


@st.cache_data(ttl=60)
def load_project_data(project_id):
    """Load complete project data."""
    # Project
    project_query = "SELECT * FROM projects WHERE id = ?"
    project = execute_query(project_query, (project_id,))[0]

    # Infrastructure
    infra_query = "SELECT * FROM infrastructure WHERE project_id = ?"
    infrastructure = execute_query(infra_query, (project_id,))

    # Deployments
    deploy_query = "SELECT * FROM deployments WHERE project_id = ? ORDER BY deployed_at DESC LIMIT 20"
    deployments = execute_query(deploy_query, (project_id,))

    # Pipelines
    pipeline_query = "SELECT * FROM pipelines WHERE project_id = ?"
    pipelines = execute_query(pipeline_query, (project_id,))

    # Metrics
    metrics_query = "SELECT * FROM metrics WHERE project_id = ? ORDER BY timestamp DESC"
    metrics = execute_query(metrics_query, (project_id,))

    # Incidents
    incidents_query = "SELECT * FROM incidents WHERE project_id = ? ORDER BY created_at DESC"
    incidents = execute_query(incidents_query, (project_id,))

    return {
        **project,
        "infrastructure": infrastructure,
        "deployments": deployments,
        "pipelines": pipelines,
        "metrics": metrics,
        "incidents": incidents,
    }


# Pages
def dashboard_page():
    """Dashboard page with overview metrics."""
    st.title("📊 DevOps Intelligence Dashboard")
    st.markdown("---")

    projects = load_projects()

    if not projects:
        st.warning("No projects found. Initialize the database to get started.")
        if st.button("Initialize Database"):
            with st.spinner("Initializing database..."):
                try:
                    initialize_devops_database()
                    st.success("Database initialized successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
        return

    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Projects", len(projects))

    with col2:
        active_projects = sum(1 for p in projects if p['status'] == 'active')
        st.metric("Active Projects", active_projects)

    with col3:
        query = "SELECT COUNT(*) as count FROM deployments WHERE status = 'success'"
        result = execute_query(query)
        st.metric("Successful Deployments", result[0]['count'])

    with col4:
        query = "SELECT COUNT(*) as count FROM incidents WHERE status = 'open'"
        result = execute_query(query)
        st.metric("Open Incidents", result[0]['count'], delta_color="inverse")

    st.markdown("---")

    # Projects table
    st.subheader("Projects")
    df = pd.DataFrame(projects)
    st.dataframe(
        df[['name', 'team_name', 'tech_stack', 'status', 'created_at']],
        width='stretch'
    )

    st.markdown("---")

    # DORA Metrics
    st.subheader("DORA Metrics")

    query = """
        SELECT p.name, m.metric_name, m.metric_value, m.unit
        FROM metrics m
        JOIN projects p ON m.project_id = p.id
        WHERE m.metric_type = 'dora'
    """
    dora_metrics = execute_query(query)

    if dora_metrics:
        df_dora = pd.DataFrame(dora_metrics)
        pivot = df_dora.pivot(index='name', columns='metric_name', values='metric_value')

        col1, col2 = st.columns(2)

        with col1:
            if 'deployment_frequency' in pivot.columns:
                fig = px.bar(pivot, y='deployment_frequency', title="Deployment Frequency")
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            if 'change_failure_rate' in pivot.columns:
                fig = px.bar(pivot, y='change_failure_rate', title="Change Failure Rate")
                st.plotly_chart(fig, use_container_width=True)


def infrastructure_analysis_page():
    """Infrastructure analysis page."""
    st.title("🏗️ Infrastructure Optimization Analysis")
    st.markdown("---")

    projects = load_projects()

    if not projects:
        st.warning("No projects found.")
        return

    # Project selection
    project_names = [p['name'] for p in projects]
    selected_project = st.selectbox("Select Project", project_names)

    project_id = next(p['id'] for p in projects if p['name'] == selected_project)

    if st.button("Analyze Infrastructure", type="primary"):
        with st.spinner("Analyzing infrastructure... This may take a moment."):
            try:
                project_data = load_project_data(project_id)
                analysis = orchestrator.analyze_infrastructure(project_data)

                st.markdown("### Analysis Results")
                st.markdown(analysis)

                # Show infrastructure details
                st.markdown("---")
                st.markdown("### Infrastructure Details")

                if project_data['infrastructure']:
                    df = pd.DataFrame(project_data['infrastructure'])
                    st.dataframe(df, use_container_width=True)

                    # Cost breakdown
                    if 'cost_per_month' in df.columns:
                        fig = px.pie(df, values='cost_per_month', names='name', title="Cost Breakdown")
                        st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                st.error(f"Analysis error: {e}")


def deployment_strategy_page():
    """Deployment strategy analysis page."""
    st.title("🚀 Deployment Strategy Analysis")
    st.markdown("---")

    projects = load_projects()

    if not projects:
        st.warning("No projects found.")
        return

    project_names = [p['name'] for p in projects]
    selected_project = st.selectbox("Select Project", project_names)

    project_id = next(p['id'] for p in projects if p['name'] == selected_project)

    if st.button("Analyze Deployment Strategy", type="primary"):
        with st.spinner("Analyzing deployment strategy..."):
            try:
                project_data = load_project_data(project_id)
                analysis = orchestrator.analyze_deployment_strategy(project_data)

                st.markdown("### Analysis Results")
                st.markdown(analysis)

                # Show deployment history
                st.markdown("---")
                st.markdown("### Recent Deployments")

                if project_data['deployments']:
                    df = pd.DataFrame(project_data['deployments'])
                    st.dataframe(df, use_container_width=True)

                    # Deployment success rate
                    success_rate = (df['status'] == 'success').mean() * 100
                    st.metric("Deployment Success Rate", f"{success_rate:.1f}%")

            except Exception as e:
                st.error(f"Analysis error: {e}")


def monitoring_page():
    """Monitoring and observability analysis page."""
    st.title("📈 Monitoring & Observability Analysis")
    st.markdown("---")

    projects = load_projects()

    if not projects:
        st.warning("No projects found.")
        return

    project_names = [p['name'] for p in projects]
    selected_project = st.selectbox("Select Project", project_names)

    project_id = next(p['id'] for p in projects if p['name'] == selected_project)

    if st.button("Analyze Monitoring Setup", type="primary"):
        with st.spinner("Analyzing monitoring and observability..."):
            try:
                project_data = load_project_data(project_id)
                analysis = orchestrator.analyze_monitoring(project_data)

                st.markdown("### Analysis Results")
                st.markdown(analysis)

                # Show incidents
                st.markdown("---")
                st.markdown("### Recent Incidents")

                if project_data['incidents']:
                    df = pd.DataFrame(project_data['incidents'])
                    st.dataframe(df, use_container_width=True)

                    # MTTR metric
                    avg_mttr = df['mttr_minutes'].mean()
                    st.metric("Average MTTR", f"{avg_mttr:.1f} minutes")

            except Exception as e:
                st.error(f"Analysis error: {e}")


def cicd_optimization_page():
    """CI/CD optimization analysis page."""
    st.title("⚙️ CI/CD Pipeline Optimization")
    st.markdown("---")

    projects = load_projects()

    if not projects:
        st.warning("No projects found.")
        return

    project_names = [p['name'] for p in projects]
    selected_project = st.selectbox("Select Project", project_names)

    project_id = next(p['id'] for p in projects if p['name'] == selected_project)

    if st.button("Analyze CI/CD Pipeline", type="primary"):
        with st.spinner("Analyzing CI/CD pipeline..."):
            try:
                project_data = load_project_data(project_id)
                analysis = orchestrator.analyze_cicd(project_data)

                st.markdown("### Analysis Results")
                st.markdown(analysis)

                # Show pipeline info
                st.markdown("---")
                st.markdown("### Pipeline Information")

                if project_data['pipelines']:
                    df = pd.DataFrame(project_data['pipelines'])
                    st.dataframe(df, use_container_width=True)

            except Exception as e:
                st.error(f"Analysis error: {e}")


def comprehensive_review_page():
    """Comprehensive DevOps review page."""
    st.title("🔍 Comprehensive DevOps Review")
    st.markdown("---")

    projects = load_projects()

    if not projects:
        st.warning("No projects found.")
        return

    project_names = [p['name'] for p in projects]
    selected_project = st.selectbox("Select Project", project_names)

    project_id = next(p['id'] for p in projects if p['name'] == selected_project)

    if st.button("Perform Comprehensive Review", type="primary"):
        with st.spinner("Performing comprehensive analysis... This will take several moments."):
            try:
                project_data = load_project_data(project_id)
                results = orchestrator.comprehensive_review(project_data)

                for domain, analysis in results.items():
                    with st.expander(f"📋 {domain.upper()} Analysis", expanded=True):
                        st.markdown(analysis)

            except Exception as e:
                st.error(f"Analysis error: {e}")


def approvals_page():
    """Approvals management page."""
    st.title("✅ Approval Management")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Pending Approvals", "Approval History"])

    with tab1:
        st.subheader("Pending Approval Requests")

        approvals = approval_manager.get_pending_approvals()

        if not approvals:
            st.success("No pending approvals.")
        else:
            for approval in approvals:
                with st.expander(f"Approval #{approval['id']} - {approval['request_type']}"):
                    st.write(f"**Requested by:** {approval['requested_by']}")
                    st.write(f"**Requested at:** {approval['requested_at']}")
                    st.json(approval['request_data'])

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.button(f"Approve #{approval['id']}", key=f"approve_{approval['id']}"):
                            try:
                                approval_manager.approve_request(
                                    approval['id'],
                                    "web_user",
                                    "Approved via web interface"
                                )
                                st.success("Approved!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {e}")

                    with col2:
                        if st.button(f"Reject #{approval['id']}", key=f"reject_{approval['id']}"):
                            reason = st.text_input("Rejection reason:", key=f"reason_{approval['id']}")
                            if reason:
                                try:
                                    approval_manager.reject_request(approval['id'], "web_user", reason)
                                    st.success("Rejected!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error: {e}")

    with tab2:
        st.subheader("Approval History")

        history = approval_manager.get_approval_history(limit=20)

        if history:
            df = pd.DataFrame(history)
            st.dataframe(df[['id', 'request_type', 'status', 'requested_by', 'reviewed_by', 'requested_at']], use_container_width=True)


def feedback_page():
    """Feedback collection page."""
    st.title("💬 Feedback")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Submit Feedback", "Feedback Statistics"])

    with tab1:
        st.subheader("Submit Your Feedback")

        feedback_type = st.selectbox(
            "Feedback Type",
            [
                "recommendation_quality",
                "analysis_accuracy",
                "system_performance",
                "feature_request",
                "bug_report",
                "general_feedback",
            ]
        )

        rating = None
        if feedback_type in ["recommendation_quality", "analysis_accuracy", "system_performance"]:
            rating = st.slider("Rating", 1, 5, 3)

        comments = st.text_area("Comments (optional)")
        submitted_by = st.text_input("Your Name (optional)", value="anonymous")

        if st.button("Submit Feedback", type="primary"):
            try:
                feedback_id = feedback_handler.submit_feedback(
                    feedback_type, rating, comments, submitted_by
                )
                st.success(f"Thank you for your feedback! (ID: {feedback_id})")
            except Exception as e:
                st.error(f"Error: {e}")

    with tab2:
        st.subheader("Feedback Statistics")

        stats = feedback_handler.get_feedback_statistics()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Feedback", stats.get('total_feedback', 0))

        with col2:
            avg_rating = stats.get('average_rating', 0) or 0
            st.metric("Average Rating", f"{avg_rating:.2f}")

        with col3:
            response_rate = stats.get('response_rate', 0) or 0
            st.metric("Response Rate", f"{response_rate:.1f}%")


def settings_page():
    """Settings page."""
    st.title("⚙️ Settings")
    st.markdown("---")

    st.subheader("System Information")

    col1, col2 = st.columns(2)

    with col1:
        st.info(f"**Application:** {settings.APP_NAME}")
        st.info(f"**Version:** {settings.APP_VERSION}")
        st.info(f"**Model:** {settings.AGENT_MODEL}")

    with col2:
        st.info(f"**API Host:** {settings.API_HOST}")
        st.info(f"**API Port:** {settings.API_PORT}")
        st.info(f"**Database:** {settings.DB_FILE}")

    st.markdown("---")
    st.subheader("Database Management")

    if st.button("Initialize Database", type="primary"):
        with st.spinner("Initializing database..."):
            try:
                initialize_devops_database()
                st.success("Database initialized successfully!")
            except Exception as e:
                st.error(f"Error: {e}")


# Route to appropriate page
if page == "Dashboard":
    dashboard_page()
elif page == "Infrastructure Analysis":
    infrastructure_analysis_page()
elif page == "Deployment Strategy":
    deployment_strategy_page()
elif page == "Monitoring & Observability":
    monitoring_page()
elif page == "CI/CD Optimization":
    cicd_optimization_page()
elif page == "Comprehensive Review":
    comprehensive_review_page()
elif page == "Approvals":
    approvals_page()
elif page == "Feedback":
    feedback_page()
elif page == "Settings":
    settings_page()
