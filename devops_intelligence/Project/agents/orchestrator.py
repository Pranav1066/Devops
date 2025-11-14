"""
DevOps Orchestrator
Coordinates multiple specialized agents for comprehensive DevOps analysis.
"""

from typing import Dict, Any, List, Optional
from .infrastructure_agent import infrastructure_optimization_agent
from .deployment_agent import deployment_strategy_agent
from .monitoring_agent import monitoring_intelligence_agent
from .cicd_agent import cicd_optimization_agent
from utils.logger import get_logger

logger = get_logger(__name__)


class DevOpsOrchestrator:
    """
    Orchestrates multiple DevOps agents to provide comprehensive analysis.
    """

    def __init__(self):
        """Initialize the orchestrator with all specialized agents."""
        self.infrastructure_agent = infrastructure_optimization_agent
        self.deployment_agent = deployment_strategy_agent
        self.monitoring_agent = monitoring_intelligence_agent
        self.cicd_agent = cicd_optimization_agent

        logger.info("DevOps Orchestrator initialized with all agents")

    def analyze_infrastructure(self, project_data: Dict[str, Any]) -> str:
        """
        Analyze infrastructure and provide optimization recommendations.

        Args:
            project_data: Project and infrastructure data

        Returns:
            Infrastructure analysis and recommendations
        """
        logger.info(f"Starting infrastructure analysis for project: {project_data.get('name')}")

        prompt = self._format_infrastructure_prompt(project_data)
        response = self.infrastructure_agent.run(prompt)

        logger.info("Infrastructure analysis completed")
        return response.content

    def analyze_deployment_strategy(self, project_data: Dict[str, Any]) -> str:
        """
        Analyze deployment patterns and recommend strategies.

        Args:
            project_data: Project and deployment data

        Returns:
            Deployment strategy analysis and recommendations
        """
        logger.info(f"Starting deployment analysis for project: {project_data.get('name')}")

        prompt = self._format_deployment_prompt(project_data)
        response = self.deployment_agent.run(prompt)

        logger.info("Deployment analysis completed")
        return response.content

    def analyze_monitoring(self, project_data: Dict[str, Any]) -> str:
        """
        Analyze monitoring and observability setup.

        Args:
            project_data: Project and monitoring data

        Returns:
            Monitoring analysis and recommendations
        """
        logger.info(f"Starting monitoring analysis for project: {project_data.get('name')}")

        prompt = self._format_monitoring_prompt(project_data)
        response = self.monitoring_agent.run(prompt)

        logger.info("Monitoring analysis completed")
        return response.content

    def analyze_cicd(self, project_data: Dict[str, Any]) -> str:
        """
        Analyze CI/CD pipelines and provide optimization recommendations.

        Args:
            project_data: Project and pipeline data

        Returns:
            CI/CD analysis and recommendations
        """
        logger.info(f"Starting CI/CD analysis for project: {project_data.get('name')}")

        prompt = self._format_cicd_prompt(project_data)
        response = self.cicd_agent.run(prompt)

        logger.info("CI/CD analysis completed")
        return response.content

    def comprehensive_review(self, project_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Perform comprehensive DevOps review across all domains.

        Args:
            project_data: Complete project data

        Returns:
            Dictionary with analysis from all agents
        """
        logger.info(f"Starting comprehensive review for project: {project_data.get('name')}")

        results = {
            "infrastructure": self.analyze_infrastructure(project_data),
            "deployment": self.analyze_deployment_strategy(project_data),
            "monitoring": self.analyze_monitoring(project_data),
            "cicd": self.analyze_cicd(project_data),
        }

        logger.info("Comprehensive review completed")
        return results

    def _format_infrastructure_prompt(self, data: Dict[str, Any]) -> str:
        """Format infrastructure data for agent analysis."""
        prompt = f"""
# Infrastructure Analysis Request

## Project Overview
- **Name**: {data.get('name', 'N/A')}
- **Team**: {data.get('team_name', 'N/A')}
- **Tech Stack**: {data.get('tech_stack', 'N/A')}

## Infrastructure Details
{self._format_infrastructure_list(data.get('infrastructure', []))}

## Cost Information
{self._format_cost_info(data.get('costs', []))}

## Current Metrics
{self._format_metrics(data.get('metrics', []))}

## Alerts & Issues
{self._format_alerts(data.get('alerts', []))}

Please provide a comprehensive infrastructure optimization analysis including:
1. Current state assessment
2. Resource utilization analysis
3. Cost optimization opportunities
4. Performance improvements
5. Scalability recommendations
6. Security considerations
7. Actionable roadmap with priorities
"""
        return prompt

    def _format_deployment_prompt(self, data: Dict[str, Any]) -> str:
        """Format deployment data for agent analysis."""
        prompt = f"""
# Deployment Strategy Analysis Request

## Project Overview
- **Name**: {data.get('name', 'N/A')}
- **Team**: {data.get('team_name', 'N/A')}
- **Environments**: {', '.join(data.get('environments', ['production', 'staging']))}

## Deployment History
{self._format_deployment_history(data.get('deployments', []))}

## Current Strategy
- **Primary Strategy**: {data.get('deployment_strategy', 'rolling')}
- **Deployment Frequency**: {data.get('deployment_frequency', 'N/A')}
- **Success Rate**: {data.get('deployment_success_rate', 'N/A')}
- **Average Duration**: {data.get('avg_deployment_duration', 'N/A')}

## Incidents Related to Deployments
{self._format_incidents(data.get('incidents', []))}

Please provide a comprehensive deployment strategy analysis including:
1. Current deployment pattern assessment
2. Risk analysis and failure patterns
3. Recommended deployment strategies
4. Progressive delivery opportunities
5. Rollback and recovery improvements
6. Implementation roadmap
7. Success metrics and KPIs
"""
        return prompt

    def _format_monitoring_prompt(self, data: Dict[str, Any]) -> str:
        """Format monitoring data for agent analysis."""
        prompt = f"""
# Monitoring & Observability Analysis Request

## Project Overview
- **Name**: {data.get('name', 'N/A')}
- **Team**: {data.get('team_name', 'N/A')}
- **Critical Services**: {', '.join(data.get('services', []))}

## Current Monitoring Setup
{self._format_monitoring_setup(data.get('monitoring_setup', {}))}

## Performance Metrics
{self._format_metrics(data.get('metrics', []))}

## Active Alerts
{self._format_alerts(data.get('alerts', []))}

## Incident History
{self._format_incidents(data.get('incidents', []))}

## SLOs and Error Budgets
{self._format_slos(data.get('slos', []))}

Please provide a comprehensive monitoring and observability analysis including:
1. Current observability maturity assessment
2. Monitoring coverage gaps
3. Alert optimization recommendations
4. Incident response improvements
5. Dashboard and visualization strategy
6. SLO/SLI recommendations
7. Tool selection and integration plan
8. Implementation roadmap
"""
        return prompt

    def _format_cicd_prompt(self, data: Dict[str, Any]) -> str:
        """Format CI/CD data for agent analysis."""
        prompt = f"""
# CI/CD Pipeline Optimization Analysis Request

## Project Overview
- **Name**: {data.get('name', 'N/A')}
- **Team**: {data.get('team_name', 'N/A')}
- **Repository**: {data.get('repository_url', 'N/A')}
- **Tech Stack**: {data.get('tech_stack', 'N/A')}

## Pipeline Configuration
{self._format_pipeline_info(data.get('pipelines', []))}

## Recent Pipeline Runs
{self._format_pipeline_runs(data.get('pipeline_runs', []))}

## DORA Metrics
{self._format_dora_metrics(data.get('dora_metrics', {}))}

## Pipeline Issues
- **Average Build Time**: {data.get('avg_build_time', 'N/A')}
- **Success Rate**: {data.get('pipeline_success_rate', 'N/A')}
- **Flaky Tests**: {data.get('flaky_test_count', 0)}

Please provide a comprehensive CI/CD optimization analysis including:
1. Pipeline performance assessment
2. Bottleneck identification
3. Build and test optimization strategies
4. Code quality and security improvements
5. Developer experience enhancements
6. DORA metrics improvement plan
7. Tool and platform recommendations
8. Implementation roadmap with quick wins
"""
        return prompt

    # Helper formatting methods
    def _format_infrastructure_list(self, infrastructure: List[Dict]) -> str:
        """Format infrastructure list."""
        if not infrastructure:
            return "No infrastructure data available"

        result = []
        for infra in infrastructure:
            result.append(f"""
### {infra.get('name', 'Unnamed')}
- Cloud Provider: {infra.get('cloud_provider', 'N/A')}
- Region: {infra.get('region', 'N/A')}
- Environment: {infra.get('environment', 'N/A')}
- Instance Type: {infra.get('instance_type', 'N/A')}
- Instance Count: {infra.get('instance_count', 'N/A')}
- Resources: {infra.get('cpu_cores', 'N/A')} cores, {infra.get('memory_gb', 'N/A')} GB RAM, {infra.get('storage_gb', 'N/A')} GB storage
- Monthly Cost: ${infra.get('cost_per_month', 0):.2f}
""")
        return "\n".join(result)

    def _format_deployment_history(self, deployments: List[Dict]) -> str:
        """Format deployment history."""
        if not deployments:
            return "No deployment history available"

        result = []
        for dep in deployments[:10]:  # Last 10 deployments
            result.append(f"""
- Version {dep.get('version', 'N/A')} to {dep.get('environment', 'N/A')}: {dep.get('status', 'N/A')} ({dep.get('duration_seconds', 0)}s) - {dep.get('deployed_at', 'N/A')}
""")
        return "\n".join(result)

    def _format_pipeline_info(self, pipelines: List[Dict]) -> str:
        """Format pipeline information."""
        if not pipelines:
            return "No pipeline data available"

        result = []
        for pipeline in pipelines:
            result.append(f"""
### {pipeline.get('name', 'Unnamed Pipeline')}
- Type: {pipeline.get('type', 'N/A')}
- Stages: {pipeline.get('total_stages', 'N/A')}
- Average Duration: {pipeline.get('average_duration_seconds', 0)}s
- Success Rate: {pipeline.get('success_rate', 0) * 100:.1f}%
- Last Run: {pipeline.get('last_run_at', 'N/A')}
""")
        return "\n".join(result)

    def _format_pipeline_runs(self, runs: List[Dict]) -> str:
        """Format recent pipeline runs."""
        if not runs:
            return "No recent pipeline runs"

        result = []
        for run in runs[:10]:
            result.append(f"""
- Run #{run.get('run_number', 'N/A')}: {run.get('status', 'N/A')} ({run.get('duration_seconds', 0)}s) - {run.get('started_at', 'N/A')}
""")
        return "\n".join(result)

    def _format_metrics(self, metrics: List[Dict]) -> str:
        """Format metrics data."""
        if not metrics:
            return "No metrics available"

        result = []
        for metric in metrics:
            result.append(f"- {metric.get('metric_name', 'N/A')}: {metric.get('metric_value', 'N/A')} {metric.get('unit', '')}")
        return "\n".join(result)

    def _format_dora_metrics(self, dora: Dict) -> str:
        """Format DORA metrics."""
        if not dora:
            return "No DORA metrics available"

        return f"""
- Deployment Frequency: {dora.get('deployment_frequency', 'N/A')}
- Lead Time for Changes: {dora.get('lead_time_for_changes', 'N/A')}
- Mean Time to Restore: {dora.get('mean_time_to_restore', 'N/A')}
- Change Failure Rate: {dora.get('change_failure_rate', 'N/A')}
"""

    def _format_incidents(self, incidents: List[Dict]) -> str:
        """Format incidents."""
        if not incidents:
            return "No recent incidents"

        result = []
        for incident in incidents:
            result.append(f"""
- [{incident.get('severity', 'N/A')}] {incident.get('title', 'N/A')}: {incident.get('status', 'N/A')} (MTTR: {incident.get('mttr_minutes', 'N/A')} min)
""")
        return "\n".join(result)

    def _format_alerts(self, alerts: List[Dict]) -> str:
        """Format alerts."""
        if not alerts:
            return "No active alerts"

        result = []
        for alert in alerts:
            result.append(f"- [{alert.get('severity', 'N/A')}] {alert.get('message', 'N/A')}")
        return "\n".join(result)

    def _format_cost_info(self, costs: List[Dict]) -> str:
        """Format cost information."""
        if not costs:
            return "No cost data available"

        total = sum(cost.get('amount', 0) for cost in costs)
        return f"Total Monthly Cost: ${total:.2f}"

    def _format_monitoring_setup(self, setup: Dict) -> str:
        """Format monitoring setup."""
        if not setup:
            return "No monitoring setup information"

        return f"""
- Monitoring Tools: {', '.join(setup.get('tools', []))}
- Metrics Collection: {setup.get('metrics_enabled', False)}
- Log Aggregation: {setup.get('logging_enabled', False)}
- Distributed Tracing: {setup.get('tracing_enabled', False)}
- APM: {setup.get('apm_enabled', False)}
"""

    def _format_slos(self, slos: List[Dict]) -> str:
        """Format SLOs."""
        if not slos:
            return "No SLOs defined"

        result = []
        for slo in slos:
            result.append(f"- {slo.get('name', 'N/A')}: Target {slo.get('target', 'N/A')}%, Current {slo.get('current', 'N/A')}%")
        return "\n".join(result)
