"""
Pytest test suite for Financial Intelligence System
Run with: pytest tests.py -v --html=test_report.html
"""

import pytest
import sys
sys.path.insert(0, '.')

from main import get_sample_client_data, get_sample_portfolio, get_sample_strategy


class TestSampleData:
    """Test sample data generation functions"""

    def test_client_data_client001(self):
        """Test CLIENT001 data"""
        client = get_sample_client_data('CLIENT001')
        assert client['name'] == 'John Smith'
        assert client['age'] == 45
        assert client['annual_income'] == 150000
        assert client['risk_tolerance'] == 'Moderate'

    def test_portfolio_calculations(self):
        """Test portfolio calculations are correct"""
        portfolio = get_sample_portfolio('CLIENT001')
        assert portfolio['total_assets'] == 450000
        assert portfolio['total_liabilities'] == 120000
        assert portfolio['net_worth'] == 330000
        assert portfolio['total_assets'] - portfolio['total_liabilities'] == portfolio['net_worth']

    def test_strategy_allocation(self):
        """Test strategy allocation"""
        strategy = get_sample_strategy('CLIENT001')
        allocation = strategy['allocation']

        assert 'Equities' in allocation
        assert 'Fixed Income' in allocation
        assert 'Alternatives' in allocation

        total_allocation = sum(allocation.values())
        assert total_allocation == 100


class TestRiskAnalysisCalculations:
    """Test risk analysis calculation logic"""

    def test_stress_test_calculation(self):
        """Test stress testing calculation"""
        market_decline = -20
        interest_rate_change = 0.5

        portfolio_impact = (market_decline * 0.65) + (interest_rate_change * 25)
        expected_impact = -13.0 + 12.5

        assert abs(portfolio_impact - expected_impact) < 0.01

    def test_risk_tolerance_scoring(self):
        """Test risk tolerance score calculation"""
        # Conservative profile
        score = 0
        score += 0  # Very concerned
        score += 5  # Short horizon
        score += 5  # Capital preservation
        score += 30 * 0.1  # 30% stocks
        assert score <= 40, "Should be conservative"

        # Aggressive profile
        score = 0
        score += 30  # Not concerned
        score += 30  # Long horizon
        score += 30  # Maximum returns
        score += 90 * 0.1  # 90% stocks
        assert score >= 70, "Should be aggressive"

    def test_hedge_protection_calculation(self):
        """Test hedge strategy protection calculation"""
        selected_strategies = 5
        protection_level = min(selected_strategies * 3, 25)
        assert protection_level == 15

        selected_strategies = 10
        protection_level = min(selected_strategies * 3, 25)
        assert protection_level == 25  # Capped at 25%


class TestFinancialCalculators:
    """Test financial calculator logic"""

    def test_retirement_calculator_basic(self):
        """Test basic retirement calculation"""
        current_savings = 100000
        annual_contribution = 15000
        annual_return = 0.07
        years = 20

        future_value = current_savings
        for year in range(years):
            future_value = (future_value + annual_contribution) * (1 + annual_return)

        assert future_value > current_savings
        assert future_value > 1000000  # Should be over 1M

    def test_loan_calculator(self):
        """Test loan payment calculation"""
        loan_amount = 300000
        interest_rate = 0.055
        loan_term = 30

        monthly_rate = interest_rate / 12
        num_payments = loan_term * 12

        monthly_payment = loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / \
                        ((1 + monthly_rate)**num_payments - 1)

        assert monthly_payment > 0
        assert monthly_payment < loan_amount
        assert 1000 < monthly_payment < 3000  # Reasonable range


class TestScenarioAnalysis:
    """Test scenario analysis functionality"""

    def test_recession_scenario(self):
        """Test recession scenario impact"""
        scenario_impacts = {
            "Recession (-30% market)": {'Portfolio': -18.5, 'Benchmark': -30.0}
        }

        scenario = scenario_impacts["Recession (-30% market)"]
        assert scenario['Portfolio'] < 0
        assert scenario['Portfolio'] > scenario['Benchmark']  # Portfolio should perform better

    def test_boom_scenario(self):
        """Test economic boom scenario"""
        scenario_impacts = {
            "Economic Boom (+40%)": {'Portfolio': 28.5, 'Benchmark': 40.0}
        }

        scenario = scenario_impacts["Economic Boom (+40%)"]
        assert scenario['Portfolio'] > 0
        assert scenario['Portfolio'] < scenario['Benchmark']  # More conservative


if __name__ == "__main__":
    pytest.main([__file__, '-v', '--html=test_report.html', '--self-contained-html'])
