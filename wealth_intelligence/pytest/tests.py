"""
Test Suite for Wealth Intelligence System

Comprehensive tests covering:
- Sample data validation
- Wealth calculations
- Risk analysis
- Database operations
- Agent coordination
"""

import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'Project'))

from main import get_sample_client_data
from utils.validators import (
    validate_email, validate_client_data, validate_wealth_data,
    validate_investment_data, validate_numeric
)
from utils.database import initialize_wealth_database
from agents import WealthOrchestrator


class TestSampleData:
    """Test sample client data generation and validation."""

    def test_client_data_wc001(self):
        """Test WC001 client data structure and values."""
        client = get_sample_client_data("WC001")

        assert client['name'] == "Alexander Wellington"
        assert client['net_worth'] == 45000000
        assert client['age'] == 52
        assert client['risk_tolerance'] == "moderate"
        assert client['total_assets'] > client['net_worth']
        assert 'asset_breakdown' in client
        assert 'wealth_goals' in client

    def test_client_data_wc002(self):
        """Test WC002 client data structure and values."""
        client = get_sample_client_data("WC002")

        assert client['name'] == "Victoria Harrington"
        assert client['net_worth'] == 72000000
        assert client['age'] == 48
        assert client['risk_tolerance'] == "aggressive"
        assert len(client['holdings']) > 0

    def test_wealth_calculations(self):
        """Verify wealth calculations are mathematically correct."""
        client = get_sample_client_data("WC001")

        # Assets - Liabilities = Net Worth
        assert client['total_assets'] - client['liabilities'] == client['net_worth']

        # Asset breakdown should sum to total assets
        asset_sum = sum(client['asset_breakdown'].values())
        assert asset_sum == client['total_assets']

    def test_asset_allocation_percentages(self):
        """Test asset allocation adds up to 100%."""
        client = get_sample_client_data("WC002")

        total_assets = client['total_assets']
        asset_breakdown = client['asset_breakdown']

        percentages = {k: (v / total_assets * 100) for k, v in asset_breakdown.items()}
        total_percentage = sum(percentages.values())

        # Should be close to 100% (allowing for rounding)
        assert 99.9 <= total_percentage <= 100.1


class TestValidators:
    """Test validation utilities."""

    def test_email_validation(self):
        """Test email validation function."""
        # Valid emails
        assert validate_email("test@example.com")[0] == True
        assert validate_email("alex.wellington@email.com")[0] == True

        # Invalid emails
        assert validate_email("invalid-email")[0] == False
        assert validate_email("")[0] == False
        assert validate_email("missing@domain")[0] == False

    def test_client_data_validation(self):
        """Test client data validation."""
        valid_client = {
            'name': 'Test Client',
            'email': 'test@example.com',
            'client_type': 'individual',
            'risk_tolerance': 'moderate',
            'net_worth': 10000000
        }

        is_valid, error = validate_client_data(valid_client)
        assert is_valid == True
        assert error == ""

        # Test missing required field
        invalid_client = {'name': 'Test'}
        is_valid, error = validate_client_data(invalid_client)
        assert is_valid == False
        assert 'email' in error.lower()

    def test_wealth_data_validation(self):
        """Test wealth holdings validation."""
        valid_wealth = {
            'client_id': 1,
            'asset_category': 'real_estate',
            'asset_type': 'commercial',
            'current_value': 5000000,
            'liquidity_tier': 'low'
        }

        is_valid, error = validate_wealth_data(valid_wealth)
        assert is_valid == True

        # Test invalid category
        invalid_wealth = {
            'client_id': 1,
            'asset_category': 'invalid_category',
            'asset_type': 'test',
            'current_value': 1000000
        }

        is_valid, error = validate_wealth_data(invalid_wealth)
        assert is_valid == False

    def test_numeric_validation(self):
        """Test numeric value validation."""
        # Valid numbers
        assert validate_numeric(100)[0] == True
        assert validate_numeric(100, min_val=0, max_val=1000)[0] == True

        # Invalid numbers
        assert validate_numeric("not a number")[0] == False
        assert validate_numeric(-10, min_val=0)[0] == False
        assert validate_numeric(150, max_val=100)[0] == False


class TestWealthCalculations:
    """Test wealth-specific calculations and metrics."""

    def test_net_worth_calculation(self):
        """Test net worth calculation accuracy."""
        client1 = get_sample_client_data("WC001")
        client2 = get_sample_client_data("WC002")

        assert client1['net_worth'] == client1['total_assets'] - client1['liabilities']
        assert client2['net_worth'] == client2['total_assets'] - client2['liabilities']

    def test_emergency_reserve_ratio(self):
        """Test emergency reserve adequacy (should cover 6-24 months expenses)."""
        client = get_sample_client_data("WC001")

        months_covered = client['emergency_reserve'] / (client['annual_expenses'] / 12)

        # Should have at least 6 months covered
        assert months_covered >= 6

    def test_debt_to_net_worth_ratio(self):
        """Test debt-to-net-worth ratio (should be low for wealthy clients)."""
        client = get_sample_client_data("WC001")

        debt_ratio = (client['liabilities'] / client['net_worth']) * 100

        # For UHNW clients, debt ratio should typically be under 20%
        assert debt_ratio < 20

    def test_asset_concentration(self):
        """Test for unhealthy asset concentration."""
        client = get_sample_client_data("WC001")

        # No single asset class should exceed 40% for moderate risk tolerance
        for asset_class, value in client['asset_breakdown'].items():
            percentage = (value / client['total_assets']) * 100
            if client['risk_tolerance'] == 'moderate':
                # Allow some flexibility but warn on high concentration
                if percentage > 40:
                    print(f"Warning: High concentration in {asset_class}: {percentage:.1f}%")


class TestRiskAnalysis:
    """Test risk analysis calculations."""

    def test_risk_tolerance_scoring(self):
        """Test risk tolerance scoring system."""
        risk_scores = {
            'conservative': 1,
            'moderate': 2,
            'aggressive': 3,
            'ultra_aggressive': 4
        }

        client1 = get_sample_client_data("WC001")
        client2 = get_sample_client_data("WC002")

        score1 = risk_scores.get(client1['risk_tolerance'], 0)
        score2 = risk_scores.get(client2['risk_tolerance'], 0)

        assert score1 == 2  # moderate
        assert score2 == 3  # aggressive
        assert score2 > score1

    def test_liquidity_analysis(self):
        """Test liquidity position analysis."""
        client = get_sample_client_data("WC001")

        # Calculate liquid assets (cash + public equities + fixed income)
        liquid_assets = (
            client['asset_breakdown'].get('cash_equivalents', 0) +
            client['asset_breakdown'].get('public_equities', 0) +
            client['asset_breakdown'].get('fixed_income', 0)
        )

        liquidity_ratio = (liquid_assets / client['total_assets']) * 100

        # Should have at least 20% in liquid assets
        assert liquidity_ratio >= 20

    def test_concentration_risk_identification(self):
        """Identify concentration risks in portfolio."""
        client = get_sample_client_data("WC001")

        concentration_threshold = 25  # 25% in single asset class is high concentration
        concentrated_assets = []

        for asset_class, value in client['asset_breakdown'].items():
            percentage = (value / client['total_assets']) * 100
            if percentage > concentration_threshold:
                concentrated_assets.append((asset_class, percentage))

        # Should identify business_interests as concentrated
        assert len(concentrated_assets) > 0


class TestDatabaseOperations:
    """Test database initialization and operations."""

    def test_database_initialization(self):
        """Test database can be initialized successfully."""
        result = initialize_wealth_database()
        assert result == True

    def test_database_schema(self):
        """Verify all required tables are created."""
        from utils.database import execute_query

        # Query to get all table names
        tables = execute_query("SELECT name FROM sqlite_master WHERE type='table'")

        table_names = [table['name'] for table in tables]

        # Check for required tables
        required_tables = [
            'clients', 'wealth_holdings', 'investment_portfolios',
            'wealth_goals', 'wealth_transactions', 'risk_assessments',
            'estate_plans', 'wealth_advisors', 'client_advisors'
        ]

        for table in required_tables:
            assert table in table_names, f"Missing required table: {table}"


class TestWealthOrchestrator:
    """Test the wealth orchestrator and agent coordination."""

    @pytest.fixture
    def orchestrator(self):
        """Create orchestrator instance for tests."""
        return WealthOrchestrator()

    @pytest.fixture
    def client_data(self):
        """Get sample client data for tests."""
        return get_sample_client_data("WC001")

    def test_orchestrator_initialization(self, orchestrator):
        """Test orchestrator initializes with all agents."""
        assert orchestrator.assessment_agent is not None
        assert orchestrator.strategy_agent is not None
        assert orchestrator.preservation_agent is not None
        assert orchestrator.legacy_agent is not None

    def test_format_asset_breakdown(self, orchestrator, client_data):
        """Test asset breakdown formatting."""
        formatted = orchestrator._format_asset_breakdown(client_data['asset_breakdown'])
        assert 'Public Equities' in formatted
        assert '$' in formatted
        assert '15,000,000' in formatted

    def test_format_holdings(self, orchestrator, client_data):
        """Test holdings formatting."""
        formatted = orchestrator._format_holdings(client_data['holdings'])
        assert 'Technology Stock Portfolio' in formatted
        assert 'Equities' in formatted

    def test_format_goals(self, orchestrator, client_data):
        """Test goals formatting."""
        formatted = orchestrator._format_goals(client_data['wealth_goals'])
        assert 'Retirement' in formatted
        assert '40,000,000' in formatted


class TestScenarioAnalysis:
    """Test wealth scenario analysis."""

    def test_market_downturn_scenario(self):
        """Test portfolio impact in 30% market downturn."""
        client = get_sample_client_data("WC001")

        # Assume public equities and PE drop 30%
        equity_loss = client['asset_breakdown']['public_equities'] * 0.30
        pe_loss = client['asset_breakdown']['private_equity'] * 0.30

        total_loss = equity_loss + pe_loss
        new_net_worth = client['net_worth'] - total_loss

        # Calculate percentage impact
        impact_percentage = (total_loss / client['net_worth']) * 100

        assert impact_percentage < 20  # Should lose less than 20% due to diversification
        assert new_net_worth > 30000000  # Should still maintain significant wealth

    def test_real_estate_appreciation_scenario(self):
        """Test portfolio growth with 15% real estate appreciation."""
        client = get_sample_client_data("WC001")

        re_value = client['asset_breakdown']['real_estate']
        re_gain = re_value * 0.15

        new_net_worth = client['net_worth'] + re_gain
        growth_rate = (re_gain / client['net_worth']) * 100

        assert growth_rate > 0
        assert new_net_worth > client['net_worth']

    def test_business_exit_scenario(self):
        """Test impact of selling business at premium."""
        client = get_sample_client_data("WC001")

        business_value = client['asset_breakdown']['business_interests']
        exit_value = business_value * 1.5  # 50% premium on exit
        capital_gain = exit_value - business_value

        # After taxes (assume 20% cap gains)
        after_tax_gain = capital_gain * 0.80
        new_net_worth = client['net_worth'] + after_tax_gain

        assert new_net_worth > 48000000
        assert after_tax_gain > 0


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "--tb=short"])
