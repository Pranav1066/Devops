"""
FastAPI REST API Server
Provides RESTful API endpoints for DevOps Intelligence System.
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime

from config import settings
from agents.orchestrator import DevOpsOrchestrator
from human_intervention import ApprovalManager, FeedbackHandler
from utils.database import execute_query
from utils.logger import get_logger
from utils.validators import (
    validate_project_data,
    validate_infrastructure_data,
    validate_deployment_data,
)

logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered DevOps Intelligence System for infrastructure optimization, deployment strategies, and monitoring intelligence"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
orchestrator = DevOpsOrchestrator()
approval_manager = ApprovalManager()
feedback_handler = FeedbackHandler()


# Request/Response Models
class ProjectData(BaseModel):
    """Project data model."""
    name: str
    description: Optional[str] = None
    team_name: str
    repository_url: Optional[str] = None
    tech_stack: Optional[str] = None
    infrastructure: Optional[List[Dict[str, Any]]] = []
    deployments: Optional[List[Dict[str, Any]]] = []
    pipelines: Optional[List[Dict[str, Any]]] = []
    metrics: Optional[List[Dict[str, Any]]] = []
    incidents: Optional[List[Dict[str, Any]]] = []


class ApprovalRequest(BaseModel):
    """Approval request model."""
    request_type: str
    request_data: Dict[str, Any]
    requested_by: str
    priority: str = "normal"


class ApprovalAction(BaseModel):
    """Approval action model."""
    reviewed_by: str
    comments: Optional[str] = None


class FeedbackRequest(BaseModel):
    """Feedback request model."""
    feedback_type: str
    rating: Optional[int] = Field(None, ge=1, le=5)
    comments: Optional[str] = None
    submitted_by: str = "anonymous"


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint with system information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "endpoints": {
            "infrastructure": "/analyze/infrastructure",
            "deployment": "/analyze/deployment",
            "monitoring": "/analyze/monitoring",
            "cicd": "/analyze/cicd",
            "comprehensive": "/analyze/comprehensive",
            "approvals": "/approvals",
            "feedback": "/feedback",
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/analyze/infrastructure")
async def analyze_infrastructure(project: ProjectData):
    """
    Analyze infrastructure and provide optimization recommendations.

    Analyzes:
    - Resource utilization and optimization
    - Cost reduction opportunities
    - Performance improvements
    - Scalability recommendations
    - Security considerations
    """
    try:
        logger.info(f"Infrastructure analysis request for: {project.name}")

        # Validate project data
        is_valid, errors = validate_project_data(project.dict())
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"errors": errors}
            )

        analysis = orchestrator.analyze_infrastructure(project.dict())

        return {
            "project": project.name,
            "analysis_type": "infrastructure",
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Infrastructure analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/analyze/deployment")
async def analyze_deployment(project: ProjectData):
    """
    Analyze deployment strategies and recommend improvements.

    Analyzes:
    - Current deployment patterns
    - Deployment success rates and failures
    - Recommended strategies (blue-green, canary, rolling)
    - Progressive delivery opportunities
    - Rollback and recovery strategies
    """
    try:
        logger.info(f"Deployment analysis request for: {project.name}")

        analysis = orchestrator.analyze_deployment_strategy(project.dict())

        return {
            "project": project.name,
            "analysis_type": "deployment",
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Deployment analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/analyze/monitoring")
async def analyze_monitoring(project: ProjectData):
    """
    Analyze monitoring and observability setup.

    Analyzes:
    - Observability maturity
    - Monitoring coverage gaps
    - Alert optimization
    - Incident response improvements
    - SLO/SLI recommendations
    """
    try:
        logger.info(f"Monitoring analysis request for: {project.name}")

        analysis = orchestrator.analyze_monitoring(project.dict())

        return {
            "project": project.name,
            "analysis_type": "monitoring",
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Monitoring analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/analyze/cicd")
async def analyze_cicd(project: ProjectData):
    """
    Analyze CI/CD pipelines and provide optimization recommendations.

    Analyzes:
    - Pipeline performance and bottlenecks
    - Build and test optimization
    - Code quality and security
    - DORA metrics improvement
    - Developer experience enhancements
    """
    try:
        logger.info(f"CI/CD analysis request for: {project.name}")

        analysis = orchestrator.analyze_cicd(project.dict())

        return {
            "project": project.name,
            "analysis_type": "cicd",
            "analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"CI/CD analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/analyze/comprehensive")
async def comprehensive_analysis(project: ProjectData):
    """
    Perform comprehensive DevOps analysis across all domains.

    Provides complete analysis of:
    - Infrastructure optimization
    - Deployment strategies
    - Monitoring & observability
    - CI/CD pipeline optimization
    """
    try:
        logger.info(f"Comprehensive analysis request for: {project.name}")

        results = orchestrator.comprehensive_review(project.dict())

        return {
            "project": project.name,
            "analysis_type": "comprehensive",
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Comprehensive analysis error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/projects")
async def list_projects():
    """List all projects."""
    try:
        query = "SELECT * FROM projects ORDER BY created_at DESC"
        projects = execute_query(query)
        return {"projects": projects}
    except Exception as e:
        logger.error(f"Error listing projects: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/projects/{project_id}")
async def get_project(project_id: int):
    """Get project details with related data."""
    try:
        # Get project
        project_query = "SELECT * FROM projects WHERE id = ?"
        projects = execute_query(project_query, (project_id,))

        if not projects:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        project = projects[0]

        # Get related data
        infra_query = "SELECT * FROM infrastructure WHERE project_id = ?"
        infrastructure = execute_query(infra_query, (project_id,))

        deploy_query = "SELECT * FROM deployments WHERE project_id = ? ORDER BY deployed_at DESC LIMIT 10"
        deployments = execute_query(deploy_query, (project_id,))

        pipeline_query = "SELECT * FROM pipelines WHERE project_id = ?"
        pipelines = execute_query(pipeline_query, (project_id,))

        metrics_query = "SELECT * FROM metrics WHERE project_id = ? ORDER BY timestamp DESC LIMIT 20"
        metrics = execute_query(metrics_query, (project_id,))

        incidents_query = "SELECT * FROM incidents WHERE project_id = ? ORDER BY created_at DESC LIMIT 10"
        incidents = execute_query(incidents_query, (project_id,))

        return {
            "project": project,
            "infrastructure": infrastructure,
            "deployments": deployments,
            "pipelines": pipelines,
            "metrics": metrics,
            "incidents": incidents,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# Approval endpoints
@app.post("/approvals")
async def submit_approval(request: ApprovalRequest):
    """Submit an approval request."""
    try:
        approval_id = approval_manager.submit_approval_request(
            request.request_type,
            request.request_data,
            request.requested_by,
            request.priority
        )

        return {
            "approval_id": approval_id,
            "status": "pending",
            "message": "Approval request submitted successfully"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error submitting approval: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/approvals/pending")
async def get_pending_approvals():
    """Get all pending approvals."""
    try:
        approvals = approval_manager.get_pending_approvals()
        return {"approvals": approvals}
    except Exception as e:
        logger.error(f"Error getting pending approvals: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/approvals/{approval_id}/approve")
async def approve_request(approval_id: int, action: ApprovalAction):
    """Approve an approval request."""
    try:
        approval_manager.approve_request(
            approval_id,
            action.reviewed_by,
            action.comments
        )

        return {"status": "approved", "message": "Request approved successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error approving request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/approvals/{approval_id}/reject")
async def reject_request(approval_id: int, action: ApprovalAction):
    """Reject an approval request."""
    try:
        if not action.comments:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Rejection reason is required"
            )

        approval_manager.reject_request(
            approval_id,
            action.reviewed_by,
            action.comments
        )

        return {"status": "rejected", "message": "Request rejected"}
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error rejecting request: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# Feedback endpoints
@app.post("/feedback")
async def submit_feedback(feedback: FeedbackRequest):
    """Submit feedback."""
    try:
        feedback_id = feedback_handler.submit_feedback(
            feedback.feedback_type,
            feedback.rating,
            feedback.comments,
            feedback.submitted_by
        )

        return {
            "feedback_id": feedback_id,
            "message": "Feedback submitted successfully"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/feedback/stats")
async def get_feedback_stats():
    """Get feedback statistics."""
    try:
        stats = feedback_handler.get_feedback_statistics()
        return {"statistics": stats}
    except Exception as e:
        logger.error(f"Error getting feedback stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/metrics/dora")
async def get_dora_metrics():
    """Get DORA metrics across all projects."""
    try:
        query = """
            SELECT
                p.name as project_name,
                m.metric_name,
                m.metric_value,
                m.unit,
                m.timestamp
            FROM metrics m
            JOIN projects p ON m.project_id = p.id
            WHERE m.metric_type = 'dora'
            ORDER BY p.name, m.metric_name
        """

        metrics = execute_query(query)
        return {"dora_metrics": metrics}
    except Exception as e:
        logger.error(f"Error getting DORA metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.API_HOST, port=settings.API_PORT)
