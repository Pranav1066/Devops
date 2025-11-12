"""
Financial Intelligence System Orchestrator - Agno Framework
Coordinates all financial agents for comprehensive wealth analysis and planning
"""

import logging
from typing import Dict, Any
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.portfolio_assessment_agent import portfolio_assessment_agent
from agents.investment_strategy_agent import investment_strategy_agent
from agents.financial_progress_agent import financial_progress_agent
from agents.financial_recommendation_agent import financial_recommendation_agent

logger = logging.getLogger(__name__)


class FinancialOrchestrator:
    """Coordinates multiple financial analysis agents"""

    def __init__(self):
        """Initialize orchestrator"""
        self.portfolio_assessment_agent = portfolio_assessment_agent
        self.investment_strategy_agent = investment_strategy_agent
        self.financial_progress_agent = financial_progress_agent
        self.financial_recommendation_agent = financial_recommendation_agent
        logger.info("Financial Orchestrator initialized")

    def assess_portfolio(self, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrate comprehensive portfolio assessment

        Args:
            portfolio_data: Portfolio details and holdings

        Returns:
            Complete portfolio assessment analysis
        """
        # Validate portfolio_data input and required fields
        if not portfolio_data:
            raise ValueError("Portfolio data cannot be empty")

        required_fields = ['total_assets', 'holdings']
        for field in required_fields:
            if field not in portfolio_data:
                raise ValueError(f"Missing required field: {field}")

        try:
            # Prepare portfolio summary for agent
            holdings_summary = ", ".join([
                f"{h['asset']} (${h['value']:,}, {h['percentage']}%)"
                for h in portfolio_data.get('holdings', [])
            ])

            total_assets = portfolio_data.get('total_assets', 0)
            total_liabilities = portfolio_data.get('total_liabilities', 0)
            net_worth = portfolio_data.get('net_worth', total_assets - total_liabilities)

            # Call portfolio_assessment_agent with portfolio data
            prompt = f"""
            Assess the following portfolio:

            Total Assets: ${total_assets:,}
            Total Liabilities: ${total_liabilities:,}
            Net Worth: ${net_worth:,}

            Holdings:
            {holdings_summary}

            Provide a comprehensive assessment including:
            1. Diversification analysis
            2. Risk assessment
            3. Asset allocation evaluation
            4. Rebalancing recommendations
            5. Performance metrics analysis
            """

            # Handle agent response and extract analysis content
            response = self.portfolio_assessment_agent.run(prompt)

            # Compile full assessment with recommendations
            assessment = {
                'status': 'success',
                'summary': str(response.content) if hasattr(response, 'content') else str(response),
                'portfolio_value': total_assets,
                'net_worth': net_worth,
                'holdings_count': len(portfolio_data.get('holdings', [])),
                'timestamp': str(__import__('datetime').datetime.now())
            }

            logger.info(f"Portfolio assessment completed successfully")
            return assessment

        except Exception as e:
            # Add error handling for agent communication failures
            logger.error(f"Portfolio assessment failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'summary': 'Failed to complete portfolio assessment'
            }

    def get_financial_progress(self, client_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get client financial progress analysis

        Args:
            client_data: Financial profile and historical data

        Returns:
            Financial progress analysis
        """
        # Validate client financial data and historical metrics
        if not client_data:
            raise ValueError("Client data cannot be empty")

        try:
            # Prepare client summary for agent
            name = client_data.get('name', 'Client')
            age = client_data.get('age', 'N/A')
            annual_income = client_data.get('annual_income', 0)
            investment_goal = client_data.get('investment_goal', 'Not specified')
            risk_tolerance = client_data.get('risk_tolerance', 'Not specified')

            # Call financial_progress_agent for trend analysis
            prompt = f"""
            Analyze financial progress for {name}:

            Age: {age}
            Annual Income: ${annual_income:,}
            Investment Goal: {investment_goal}
            Risk Tolerance: {risk_tolerance}

            Provide analysis on:
            1. Progress toward financial goals
            2. Savings rate and wealth accumulation
            3. Net worth growth trajectory
            4. Areas needing attention
            5. Milestone achievements
            """

            # Handle agent response
            response = self.financial_progress_agent.run(prompt)

            # Compile progress report with visualizable metrics
            progress_report = {
                'status': 'success',
                'analysis': str(response.content) if hasattr(response, 'content') else str(response),
                'client_name': name,
                'client_age': age,
                'annual_income': annual_income,
                'goal': investment_goal,
                'timestamp': str(__import__('datetime').datetime.now())
            }

            logger.info(f"Financial progress analysis completed for {name}")
            return progress_report

        except Exception as e:
            # Add error handling and fallback progress summary
            logger.error(f"Financial progress analysis failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'analysis': 'Failed to complete progress analysis'
            }

    def get_investment_strategy(self, client_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get personalized investment strategy

        Args:
            client_data: Client profile and financial situation

        Returns:
            Investment strategy recommendation
        """
        # Validate client profile and financial goals
        if not client_data:
            raise ValueError("Client data cannot be empty")

        try:
            # Extract client information
            name = client_data.get('name', 'Client')
            age = client_data.get('age', 'N/A')
            annual_income = client_data.get('annual_income', 0)
            investment_goal = client_data.get('investment_goal', 'Not specified')
            risk_tolerance = client_data.get('risk_tolerance', 'Moderate')
            occupation = client_data.get('occupation', 'Not specified')

            # Call investment_strategy_agent to recommend strategy
            prompt = f"""
            Create a personalized investment strategy for {name}:

            Age: {age}
            Occupation: {occupation}
            Annual Income: ${annual_income:,}
            Investment Goal: {investment_goal}
            Risk Tolerance: {risk_tolerance}

            Provide recommendations including:
            1. Optimal asset allocation (stocks, bonds, alternatives)
            2. Specific investment vehicles (ETFs, mutual funds, etc.)
            3. Implementation roadmap and timeline
            4. Risk mitigation strategies
            5. Rebalancing schedule
            6. Expected returns and time horizon
            """

            # Handle agent response
            response = self.investment_strategy_agent.run(prompt)

            # Compile implementation roadmap and timeline
            strategy = {
                'status': 'success',
                'strategy': str(response.content) if hasattr(response, 'content') else str(response),
                'client_name': name,
                'risk_profile': risk_tolerance,
                'goal': investment_goal,
                'timestamp': str(__import__('datetime').datetime.now())
            }

            logger.info(f"Investment strategy generated for {name}")
            return strategy

        except Exception as e:
            # Add error handling for strategy generation failures
            logger.error(f"Investment strategy generation failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'strategy': 'Failed to generate investment strategy'
            }

    def get_financial_recommendations(self, client_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get personalized financial recommendations

        Args:
            client_data: Comprehensive financial profile

        Returns:
            Financial recommendations
        """
        # Validate comprehensive client profile and financial history
        if not client_data:
            raise ValueError("Client data cannot be empty")

        try:
            # Extract comprehensive client information
            name = client_data.get('name', 'Client')
            age = client_data.get('age', 'N/A')
            annual_income = client_data.get('annual_income', 0)
            investment_goal = client_data.get('investment_goal', 'Not specified')
            risk_tolerance = client_data.get('risk_tolerance', 'Moderate')
            total_assets = client_data.get('total_assets', 0)
            total_liabilities = client_data.get('total_liabilities', 0)
            net_worth = client_data.get('net_worth', 0)

            # Call financial_recommendation_agent to get recommendations
            prompt = f"""
            Provide personalized financial recommendations for {name}:

            Personal Profile:
            - Age: {age}
            - Annual Income: ${annual_income:,}
            - Investment Goal: {investment_goal}
            - Risk Tolerance: {risk_tolerance}

            Financial Position:
            - Total Assets: ${total_assets:,}
            - Total Liabilities: ${total_liabilities:,}
            - Net Worth: ${net_worth:,}

            Provide actionable recommendations for:
            1. Tax optimization strategies
            2. Debt management and reduction
            3. Insurance and protection needs
            4. Investment portfolio optimization
            5. Emergency fund sizing
            6. Retirement planning improvements
            7. Estate planning considerations
            8. Short-term and long-term action items
            """

            # Handle agent response
            response = self.financial_recommendation_agent.run(prompt)

            # Structure investment optimization suggestions
            recommendations = {
                'status': 'success',
                'recommendations': str(response.content) if hasattr(response, 'content') else str(response),
                'client_name': name,
                'net_worth': net_worth,
                'goal': investment_goal,
                'timestamp': str(__import__('datetime').datetime.now())
            }

            logger.info(f"Financial recommendations generated for {name}")
            return recommendations

        except Exception as e:
            # Add error handling for recommendation generation failures
            logger.error(f"Financial recommendations generation failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'recommendations': 'Failed to generate financial recommendations'
            }


# Create singleton instance
orchestrator = FinancialOrchestrator()
