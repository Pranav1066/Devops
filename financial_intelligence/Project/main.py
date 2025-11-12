"""
Main entry point for Financial Intelligence & Investment Planning System
Supports multiple interfaces: CLI, Streamlit UI, and API
"""

import argparse
import sys
import subprocess
from pathlib import Path

from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Check if we're running under Streamlit
try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False


def get_sample_client_data(client_id):
    """Generate sample data for a client"""
    import random
    from datetime import datetime, timedelta

    sample_data = {
        "CLIENT001": {
            "name": "John Smith",
            "age": 45,
            "occupation": "Software Engineer",
            "email": "john.smith@example.com",
            "phone": "(555) 123-4567",
            "annual_income": 150000,
            "investment_goal": "Retirement Planning",
            "risk_tolerance": "Moderate"
        },
        "CLIENT002": {
            "name": "Sarah Johnson",
            "age": 38,
            "occupation": "Marketing Manager",
            "email": "sarah.johnson@example.com",
            "phone": "(555) 234-5678",
            "annual_income": 120000,
            "investment_goal": "Wealth Growth",
            "risk_tolerance": "Aggressive"
        },
        "CLIENT003": {
            "name": "Michael Chen",
            "age": 55,
            "occupation": "Business Owner",
            "email": "michael.chen@example.com",
            "phone": "(555) 345-6789",
            "annual_income": 250000,
            "investment_goal": "Estate Planning",
            "risk_tolerance": "Conservative"
        }
    }

    return sample_data.get(client_id, sample_data["CLIENT001"])


def get_sample_portfolio(client_id):
    """Generate sample portfolio data"""
    return {
        "total_assets": 450000,
        "total_liabilities": 120000,
        "net_worth": 330000,
        "holdings": [
            {"asset": "US Stocks", "value": 180000, "percentage": 45},
            {"asset": "International Stocks", "value": 90000, "percentage": 22.5},
            {"asset": "Bonds", "value": 80000, "percentage": 20},
            {"asset": "Real Estate", "value": 50000, "percentage": 12.5}
        ]
    }


def get_sample_strategy(client_id):
    """Generate sample investment strategy"""
    return {
        "strategy_name": "Balanced Growth Portfolio",
        "description": "A diversified portfolio designed for long-term growth with moderate risk management",
        "allocation": {
            "Equities": 65,
            "Fixed Income": 25,
            "Alternatives": 10
        },
        "expected_return": "7-9% annually",
        "time_horizon": "20 years",
        "rebalance_frequency": "Quarterly",
        "key_actions": [
            "Increase international stock allocation",
            "Add emerging market bonds",
            "Rebalance quarterly",
            "Increase emergency fund to 6 months"
        ]
    }


def render_streamlit_ui():
    """Render the Streamlit UI"""
    logger.info("Rendering Streamlit UI")

    st.set_page_config(
        page_title="Financial Intelligence System",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for better styling
    st.markdown("""
        <style>
        /* Main container styling */
        .main {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            background-attachment: fixed;
        }

        /* Metric cards */
        .metric-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 20px;
            border-radius: 15px;
            margin: 10px 0;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }

        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #2C3E50 0%, #3498DB 100%);
            color: white;
        }

        /* Button styling */
        .stButton>button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 25px;
            font-weight: bold;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }

        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.2);
        }

        /* Headers */
        h1, h2, h3 {
            color: #2C3E50;
            font-weight: 700;
        }

        /* Cards and containers */
        .element-container {
            transition: transform 0.2s ease;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }

        .stTabs [data-baseweb="tab"] {
            background-color: #f0f2f6;
            border-radius: 10px 10px 0 0;
            padding: 10px 20px;
            font-weight: 600;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        /* Progress bars */
        .stProgress > div > div > div > div {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        }

        /* Expander */
        .streamlit-expanderHeader {
            background-color: #f0f2f6;
            border-radius: 10px;
            font-weight: 600;
        }

        /* Metric styling */
        [data-testid="stMetricValue"] {
            font-size: 2rem;
            font-weight: 700;
            color: #2C3E50;
        }

        /* Success/Warning/Error boxes */
        .stSuccess, .stWarning, .stError, .stInfo {
            border-radius: 10px;
            padding: 15px;
            margin: 10px 0;
        }
        </style>
    """, unsafe_allow_html=True)

    # Animated title
    st.markdown("""
        <h1 style='text-align: center;
                   background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                   -webkit-background-clip: text;
                   -webkit-text-fill-color: transparent;
                   font-size: 3rem;
                   font-weight: 900;
                   padding: 20px;
                   text-shadow: 2px 2px 4px rgba(0,0,0,0.1);'>
            💰 Financial Intelligence & Investment Planning System
        </h1>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Sidebar - Client Selection
    st.sidebar.header("🔍 Client Selection")
    default_clients = ["CLIENT001", "CLIENT002", "CLIENT003"]
    selected_client = st.sidebar.selectbox(
        "Select or Enter Client ID",
        default_clients,
        index=0,
        help="Choose a client to view their financial data"
    )

    # Get client data
    client_data = get_sample_client_data(selected_client)

    # Display client info in sidebar with expandable section
    with st.sidebar.expander("👤 Client Details", expanded=True):
        st.write(f"**Name:** {client_data['name']}")
        st.write(f"**Age:** {client_data['age']}")
        st.write(f"**Email:** {client_data['email']}")
        st.write(f"**Phone:** {client_data['phone']}")
        st.write(f"**Occupation:** {client_data['occupation']}")
        st.write(f"**Annual Income:** ${client_data['annual_income']:,.0f}")
        st.write(f"**Investment Goal:** {client_data['investment_goal']}")
        st.write(f"**Risk Level:** {client_data['risk_tolerance']}")

    # Add filters in sidebar
    st.sidebar.markdown("---")
    st.sidebar.header("⚙️ Filters & Options")

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(
            __import__('datetime').date(2024, 1, 1),
            __import__('datetime').date(2024, 12, 31)
        )
    )

    show_alerts = st.sidebar.checkbox("🚨 Show Alerts", value=True)
    show_advanced = st.sidebar.checkbox("📊 Advanced Analytics", value=False)

    # Sidebar navigation
    st.sidebar.markdown("---")
    st.sidebar.header("📱 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["Dashboard", "Portfolio Assessment", "Investment Strategy", "Financial Report", "Recommendations", "Tools & Calculators", "Performance Analytics", "Risk Analysis"]
    )

    if page == "Dashboard":
        st.header("📊 Dashboard")

        # Alerts Section
        if show_alerts:
            with st.container():
                st.warning("⚠️ Portfolio rebalancing recommended - Asset allocation drifted 3% from target")
                st.info("ℹ️ New investment opportunity available - International bonds with 5.2% yield")
                st.success("✅ Tax-loss harvesting opportunity identified - Potential $8,500 savings")

        # Key Metrics
        st.markdown("### 📈 Key Financial Metrics")
        col1, col2, col3, col4 = st.columns(4)

        portfolio = get_sample_portfolio(selected_client)

        with col1:
            st.metric("💰 Total Assets", f"${portfolio['total_assets']:,.0f}", delta="↑ 5.2%")

        with col2:
            st.metric("📊 Net Worth", f"${portfolio['net_worth']:,.0f}", delta="↑ 6.8%")

        with col3:
            st.metric("💵 Annual Income", f"${client_data['annual_income']:,.0f}", delta="→")

        with col4:
            debt_ratio = (portfolio['total_liabilities']/portfolio['total_assets']*100)
            st.metric("📉 Debt Ratio", f"{debt_ratio:.1f}%", delta="↓ 1.2%")

        st.markdown("---")

        # Dashboard Tabs
        tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Performance", "Allocations", "Insights"])

        with tab1:
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### Asset Distribution")
                holdings = portfolio['holdings']
                pie_data = {h['asset']: h['value'] for h in holdings}

                import pandas as pd
                df_pie = pd.DataFrame(list(pie_data.items()), columns=['Asset', 'Value'])
                st.write(df_pie)

            with col2:
                st.markdown("#### Financial Health Score")
                health_score = 78
                col_health = st.columns(1)[0]
                st.progress(health_score/100)
                st.write(f"Score: {health_score}/100 - Good")
                st.write("""
                - ✅ Adequate emergency fund
                - ✅ Diversified portfolio
                - ⚠️ High debt ratio
                - ✅ Good income stability
                """)

        with tab2:
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### YTD Performance")
                import numpy as np
                months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                returns = np.random.uniform(0.5, 2.5, 12)

                import pandas as pd
                df_perf = pd.DataFrame({'Month': months, 'Return %': returns})
                st.line_chart(data=df_perf.set_index('Month'))

            with col2:
                st.markdown("#### Comparison with Benchmark")
                benchmark_data = {
                    'Portfolio': 8.5,
                    'S&P 500': 8.2,
                    'Target': 7.0
                }
                st.bar_chart(benchmark_data)

        with tab3:
            st.markdown("#### Current Asset Allocation")
            col1, col2 = st.columns(2)

            with col1:
                holdings = portfolio['holdings']
                import pandas as pd
                df_holdings = pd.DataFrame(holdings)
                st.dataframe(df_holdings, width='stretch')

            with col2:
                holdings = portfolio['holdings']
                pie_data = {h['asset']: h['percentage'] for h in holdings}
                st.write("**Allocation Breakdown:**")
                for asset, pct in pie_data.items():
                    st.write(f"{asset}: {pct}%")

        with tab4:
            st.markdown("#### Key Insights")
            col1, col2 = st.columns(2)

            with col1:
                st.info("💡 **Insight 1:** Your international exposure is below optimal for your risk profile")
                st.info("💡 **Insight 2:** Consider increasing bond allocation in next 6 months")

            with col2:
                st.warning("⚠️ **Action Item:** Review insurance coverage annually")
                st.success("✅ **Positive:** Excellent savings rate - 25% of income")

        st.markdown("---")
        st.info("👋 Welcome to your personalized Financial Intelligence Dashboard! Use the navigation menu to explore detailed analysis.")

    elif page == "Portfolio Assessment":
        st.header(f"Portfolio Assessment - {client_data['name']}")
        logger.info(f"Portfolio assessment for client {selected_client}")

        portfolio = get_sample_portfolio(selected_client)

        st.success(f"✅ Portfolio data loaded for {client_data['name']}")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Assets", f"${portfolio['total_assets']:,.0f}")
        with col2:
            st.metric("Total Liabilities", f"${portfolio['total_liabilities']:,.0f}")
        with col3:
            st.metric("Net Worth", f"${portfolio['net_worth']:,.0f}")

        st.markdown("#### Portfolio Holdings")
        holdings_data = portfolio['holdings']

        col1, col2 = st.columns(2)
        with col1:
            # Table
            st.dataframe(
                [{
                    "Asset Class": h['asset'],
                    "Value": f"${h['value']:,.0f}",
                    "Allocation": f"{h['percentage']}%"
                } for h in holdings_data],
                width='stretch'
            )

        with col2:
            # Chart
            import streamlit as st_chart
            chart_data = {h['asset']: h['percentage'] for h in holdings_data}
            st.bar_chart(chart_data)

        st.markdown("#### Assessment Summary")
        st.write("""
        - **Diversification Score:** 8.5/10 - Well diversified across asset classes
        - **Risk Profile:** Appropriate for moderate risk tolerance
        - **Liquidity:** Good - 40% in liquid assets
        - **Recommendation:** Portfolio aligns well with stated investment goals
        """)

    elif page == "Investment Strategy":
        st.header(f"Investment Strategy - {client_data['name']}")
        logger.info(f"Investment strategy for client {selected_client}")

        strategy = get_sample_strategy(selected_client)

        st.success(f"✅ Strategy generated for {client_data['name']}")

        st.markdown(f"### {strategy['strategy_name']}")
        st.write(strategy['description'])

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Asset Allocation")
            allocation_data = strategy['allocation']
            st.bar_chart(allocation_data)

        with col2:
            st.markdown("#### Strategy Details")
            st.write(f"**Expected Return:** {strategy['expected_return']}")
            st.write(f"**Time Horizon:** {strategy['time_horizon']}")
            st.write(f"**Rebalance Frequency:** {strategy['rebalance_frequency']}")

        st.markdown("#### Recommended Actions")
        for i, action in enumerate(strategy['key_actions'], 1):
            st.write(f"{i}. {action}")

    elif page == "Financial Report":
        st.header(f"Financial Report - {client_data['name']}")
        logger.info(f"Financial report for client {selected_client}")

        st.success(f"✅ Report generated for {client_data['name']}")

        # Summary Section
        st.markdown("### Executive Summary")
        st.write(f"""
        **Client:** {client_data['name']} (Age {client_data['age']})
        **Occupation:** {client_data['occupation']}
        **Annual Income:** ${client_data['annual_income']:,.0f}
        **Investment Goal:** {client_data['investment_goal']}
        **Risk Tolerance:** {client_data['risk_tolerance']}
        """)

        # Financial Overview
        st.markdown("### Financial Overview")
        portfolio = get_sample_portfolio(selected_client)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Assets", f"${portfolio['total_assets']:,.0f}", delta="↑ 5.2%")
        with col2:
            st.metric("Net Worth", f"${portfolio['net_worth']:,.0f}", delta="↑ 6.8%")
        with col3:
            st.metric("Debt-to-Asset Ratio", f"{(portfolio['total_liabilities']/portfolio['total_assets']*100):.1f}%", delta="↓ 1.2%")

        # Recommendations
        st.markdown("### Key Recommendations")
        st.write("""
        1. **Increase Emergency Fund** - Target 6 months of expenses ($75,000)
        2. **Review Insurance Coverage** - Ensure adequate life and disability insurance
        3. **Tax Optimization** - Consider tax-loss harvesting strategies
        4. **Diversify Holdings** - Add international exposure to current portfolio
        5. **Retirement Planning** - Maximize 401(k) contributions
        """)

    elif page == "Recommendations":
        st.header(f"Recommendations - {client_data['name']}")
        logger.info(f"Recommendations for client {selected_client}")

        st.success(f"✅ Recommendations generated for {client_data['name']}")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Short-Term (0-6 months)")
            st.write("""
            - Build emergency fund to $75,000
            - Review and update insurance policies
            - Consolidate investment accounts
            - Set up automatic rebalancing
            """)

        with col2:
            st.markdown("#### Medium-Term (6-18 months)")
            st.write("""
            - Implement tax-loss harvesting
            - Add international bonds allocation
            - Consider additional income streams
            - Review and optimize tax planning
            """)

        st.markdown("#### Long-Term (2+ years)")
        st.write("""
        - Transition to growth-focused portfolio
        - Plan for major life events
        - Build wealth accumulation strategy
        - Plan for retirement (target age 65)
        """)

    elif page == "Tools & Calculators":
        st.header("🛠️ Financial Tools & Calculators")
        logger.info(f"Tools & Calculators accessed for client {selected_client}")

        tool_tabs = st.tabs([
            "Retirement Calculator",
            "Investment Return",
            "Loan Calculator",
            "Savings Goal",
            "Tax Calculator"
        ])

        with tool_tabs[0]:
            st.markdown("### 🏖️ Retirement Calculator")
            col1, col2 = st.columns(2)

            with col1:
                current_age = st.slider("Current Age", 20, 70, value=client_data['age'])
                retirement_age = st.slider("Retirement Age", 50, 85, value=65)
                current_savings = st.number_input("Current Retirement Savings ($)", value=100000, step=10000)

            with col2:
                annual_contribution = st.number_input("Annual Contribution ($)", value=15000, step=1000)
                annual_return = st.slider("Expected Annual Return (%)", 3.0, 12.0, value=7.0, step=0.5)
                inflation_rate = st.slider("Inflation Rate (%)", 1.0, 5.0, value=2.5, step=0.1)

            if st.button("Calculate Retirement Projection"):
                years_to_retirement = retirement_age - current_age
                # Simple calculation
                future_value = current_savings
                for year in range(years_to_retirement):
                    future_value = (future_value + annual_contribution) * (1 + annual_return/100)

                st.success(f"✅ Projected Retirement Savings: ${future_value:,.0f}")
                st.info(f"📊 Adjusted for inflation: ${future_value / ((1 + inflation_rate/100) ** years_to_retirement):,.0f}")

                # Display projection chart
                import pandas as pd
                projection = []
                val = current_savings
                for year in range(years_to_retirement + 1):
                    projection.append({'Year': current_age + year, 'Amount': val})
                    if year < years_to_retirement:
                        val = (val + annual_contribution) * (1 + annual_return/100)

                df_proj = pd.DataFrame(projection)
                st.line_chart(data=df_proj.set_index('Year'))

        with tool_tabs[1]:
            st.markdown("### 📈 Investment Return Calculator")
            col1, col2 = st.columns(2)

            with col1:
                initial_investment = st.number_input("Initial Investment ($)", value=50000, step=5000)
                monthly_contribution = st.number_input("Monthly Contribution ($)", value=500, step=50)

            with col2:
                years_invested = st.slider("Investment Period (Years)", 1, 40, value=20)
                expected_return = st.slider("Expected Annual Return (%)", 1.0, 15.0, value=7.0, step=0.5)

            if st.button("Calculate Returns"):
                total_contributed = initial_investment + (monthly_contribution * 12 * years_invested)
                final_value = initial_investment
                for month in range(years_invested * 12):
                    final_value = (final_value + monthly_contribution) * (1 + expected_return/100/12)

                gain = final_value - total_contributed

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Invested", f"${total_contributed:,.0f}")
                with col2:
                    st.metric("Final Value", f"${final_value:,.0f}")
                with col3:
                    st.metric("Total Gain", f"${gain:,.0f}", delta=f"{(gain/total_contributed)*100:.1f}%")

        with tool_tabs[2]:
            st.markdown("### 🏦 Loan Calculator")
            col1, col2 = st.columns(2)

            with col1:
                loan_amount = st.number_input("Loan Amount ($)", value=300000, step=10000)
                interest_rate = st.slider("Annual Interest Rate (%)", 2.0, 10.0, value=5.5, step=0.1)

            with col2:
                loan_term = st.selectbox("Loan Term", [15, 20, 30])

            if st.button("Calculate Monthly Payment"):
                monthly_rate = interest_rate / 100 / 12
                num_payments = loan_term * 12
                if monthly_rate == 0:
                    monthly_payment = loan_amount / num_payments
                else:
                    monthly_payment = loan_amount * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)

                total_paid = monthly_payment * num_payments
                total_interest = total_paid - loan_amount

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Monthly Payment", f"${monthly_payment:,.2f}")
                with col2:
                    st.metric("Total Interest", f"${total_interest:,.0f}")
                with col3:
                    st.metric("Total Amount Paid", f"${total_paid:,.0f}")

        with tool_tabs[3]:
            st.markdown("### 🎯 Savings Goal Calculator")
            col1, col2 = st.columns(2)

            with col1:
                goal_amount = st.number_input("Savings Goal Amount ($)", value=100000, step=10000)
                current_amount = st.number_input("Current Savings ($)", value=25000, step=5000)

            with col2:
                months_to_goal = st.slider("Months to Reach Goal", 1, 120, value=36)

            if st.button("Calculate Required Savings"):
                remaining_needed = goal_amount - current_amount
                monthly_savings = remaining_needed / months_to_goal

                st.success(f"✅ Required Monthly Savings: ${monthly_savings:,.2f}")
                st.info(f"📅 Time to Goal: {months_to_goal} months ({months_to_goal/12:.1f} years)")

        with tool_tabs[4]:
            st.markdown("### 💸 Tax Calculator")
            col1, col2 = st.columns(2)

            with col1:
                gross_income = st.number_input("Gross Income ($)", value=150000, step=10000)
                capital_gains = st.number_input("Capital Gains ($)", value=10000, step=1000)

            with col2:
                state = st.selectbox("State", ["CA", "NY", "TX", "FL", "Other"])
                filing_status = st.selectbox("Filing Status", ["Single", "Married Filing Jointly", "Head of Household"])

            if st.button("Calculate Estimated Taxes"):
                # Simplified tax calculation
                federal_tax = gross_income * 0.22  # Average rate
                state_tax = gross_income * 0.05
                capital_gains_tax = capital_gains * 0.15

                total_tax = federal_tax + state_tax + capital_gains_tax
                after_tax = gross_income - total_tax

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Federal Tax", f"${federal_tax:,.0f}")
                with col2:
                    st.metric("State Tax", f"${state_tax:,.0f}")
                with col3:
                    st.metric("Capital Gains Tax", f"${capital_gains_tax:,.0f}")

                st.warning(f"**Total Tax Liability:** ${total_tax:,.0f}")
                st.success(f"**After-Tax Income:** ${after_tax:,.0f}")

    elif page == "Performance Analytics":
        st.header("📊 Performance Analytics")
        logger.info(f"Performance analytics for client {selected_client}")

        analytics_tabs = st.tabs([
            "Returns Analysis",
            "Risk Metrics",
            "Correlation Matrix",
            "Historical Comparison",
            "Custom Reports"
        ])

        with analytics_tabs[0]:
            st.markdown("### 📈 Returns Analysis")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### YTD Returns by Asset Class")
                import pandas as pd
                returns_data = {
                    'US Stocks': 12.5,
                    'Intl Stocks': 8.3,
                    'Bonds': 3.2,
                    'Real Estate': 6.8
                }
                st.bar_chart(returns_data)

            with col2:
                st.markdown("#### Rolling 12-Month Returns")
                import numpy as np
                months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                rolling_returns = np.array([6.2, 7.1, 8.3, 7.9, 9.1, 8.5, 7.8, 8.9, 9.2, 8.7, 9.3, 9.5])

                df_rolling = pd.DataFrame({'Month': months, 'Return %': rolling_returns})
                st.line_chart(data=df_rolling.set_index('Month'))

        with analytics_tabs[1]:
            st.markdown("### 📊 Risk Metrics")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Volatility (Std Dev)", "8.5%")

            with col2:
                st.metric("Sharpe Ratio", "1.25")

            with col3:
                st.metric("Beta", "0.95")

            with col4:
                st.metric("Max Drawdown", "-12.3%")

            st.markdown("#### Risk Breakdown")
            risk_data = {
                'Market Risk': 60,
                'Interest Rate Risk': 20,
                'Inflation Risk': 15,
                'Other': 5
            }

            import pandas as pd
            df_risk = pd.DataFrame(list(risk_data.items()), columns=['Risk Type', 'Percentage'])
            st.bar_chart(data=df_risk.set_index('Risk Type'))

        with analytics_tabs[2]:
            st.markdown("### 🔗 Correlation Matrix")
            import pandas as pd
            import numpy as np

            correlation_matrix = np.array([
                [1.0, 0.75, -0.2, 0.6],
                [0.75, 1.0, -0.15, 0.65],
                [-0.2, -0.15, 1.0, 0.1],
                [0.6, 0.65, 0.1, 1.0]
            ])

            df_corr = pd.DataFrame(
                correlation_matrix,
                columns=['US Stocks', 'Intl Stocks', 'Bonds', 'Real Estate'],
                index=['US Stocks', 'Intl Stocks', 'Bonds', 'Real Estate']
            )

            st.dataframe(df_corr, width='stretch')

        with analytics_tabs[3]:
            st.markdown("### 📅 Historical Comparison")
            period = st.selectbox("Compare Period", ["1 Year", "3 Years", "5 Years", "10 Years"])

            comparison_data = {
                '2022': -8.5,
                '2023': 12.3,
                '2024 (YTD)': 9.5
            }

            import pandas as pd
            df_hist = pd.DataFrame(list(comparison_data.items()), columns=['Year', 'Return %'])
            st.bar_chart(data=df_hist.set_index('Year'))

        with analytics_tabs[4]:
            st.markdown("### 📋 Custom Reports")

            report_type = st.selectbox("Select Report Type", [
                "Full Portfolio Analysis",
                "Tax Efficiency Report",
                "Risk Assessment",
                "Peer Comparison",
                "Goal Progress Report"
            ])

            if st.button("Generate Report"):
                st.success(f"✅ {report_type} generated successfully!")
                st.download_button(
                    label="📥 Download PDF Report",
                    data="Report data",
                    file_name=f"{report_type.replace(' ', '_').lower()}.pdf",
                    mime="application/pdf"
                )

    elif page == "Risk Analysis":
        st.header("⚠️ Risk Analysis")
        logger.info(f"Risk analysis for client {selected_client}")

        risk_tabs = st.tabs([
            "Risk Profile",
            "Stress Testing",
            "Scenario Analysis",
            "Risk Tolerance",
            "Hedge Strategies"
        ])

        with risk_tabs[0]:
            st.markdown("### 📋 Risk Profile Assessment")

            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Current Risk Level:** {client_data['risk_tolerance']}")

                current_portfolio_risk = {
                    'Equities': 65,
                    'Fixed Income': 25,
                    'Alternatives': 10
                }

                import pandas as pd
                df_risk = pd.DataFrame(list(current_portfolio_risk.items()), columns=['Asset Class', 'Allocation %'])
                st.bar_chart(data=df_risk.set_index('Asset Class'))

            with col2:
                st.write("**Risk Metrics:**")
                st.write("""
                - Portfolio Volatility: 8.5% (within target)
                - Correlation: Good diversification
                - Downside Protection: 85% coverage
                - Recovery Time: 2-3 years
                """)

        with risk_tabs[1]:
            st.markdown("### 🧪 Stress Testing")

            st.write("**Test scenario impact on portfolio:**")

            col1, col2 = st.columns(2)

            with col1:
                market_decline = st.slider("Market Decline Scenario (%)", -50, 0, value=-20, key="stress_market")

            with col2:
                interest_rate_change = st.slider("Interest Rate Change (%)", -2.0, 2.0, value=0.5, step=0.1, key="stress_interest")

            if st.button("Run Stress Test", key="btn_stress_test"):
                portfolio = get_sample_portfolio(selected_client)
                net_worth = portfolio['net_worth']

                portfolio_impact = (market_decline * 0.65) + (interest_rate_change * 25)
                estimated_loss = abs(portfolio_impact * net_worth / 100)

                st.warning(f"⚠️ Estimated Portfolio Impact: {portfolio_impact:.2f}%")
                st.error(f"💰 Estimated Loss: ${estimated_loss:,.0f}")

                st.markdown("---")
                st.markdown("**Recovery Projections:**")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("⏱️ Recovery Time", "18-24 months")
                with col2:
                    st.metric("📈 Expected Recovery", "95% of loss")
                with col3:
                    st.metric("⚠️ Risk Level", "Medium")

                # Add recovery chart
                st.markdown("**Recovery Timeline:**")
                import pandas as pd
                recovery_timeline = pd.DataFrame({
                    'Month': [0, 6, 12, 18, 24],
                    'Portfolio Value': [
                        net_worth + (portfolio_impact * net_worth / 100),
                        net_worth + (portfolio_impact * net_worth / 100) * 0.7,
                        net_worth + (portfolio_impact * net_worth / 100) * 0.4,
                        net_worth + (portfolio_impact * net_worth / 100) * 0.15,
                        net_worth
                    ]
                })
                st.line_chart(data=recovery_timeline.set_index('Month'))

        with risk_tabs[2]:
            st.markdown("### 🎬 Scenario Analysis")

            col1, col2 = st.columns([2, 1])

            with col1:
                scenario = st.selectbox("Select Economic Scenario", [
                    "Recession (-30% market)",
                    "Inflation Surge (+5% rates)",
                    "Geopolitical Crisis (-15%)",
                    "Technology Bubble (-25%)",
                    "Economic Boom (+40%)"
                ], key="scenario_selector")

            with col2:
                time_period = st.selectbox("Impact Duration", ["3 months", "6 months", "1 year", "2 years"], key="scenario_duration")

            if st.button("🔍 Analyze Scenario", key="btn_scenario_analyze"):
                with st.spinner("Analyzing scenario impact..."):
                    import time
                    time.sleep(1)  # Simulate analysis

                st.success(f"✅ Analysis Complete: {scenario}")

                # Scenario-specific impacts
                scenario_impacts = {
                    "Recession (-30% market)": {'Portfolio': -18.5, 'Benchmark': -30.0, 'Best Case': -10.2, 'Worst Case': -35.5},
                    "Inflation Surge (+5% rates)": {'Portfolio': -8.5, 'Benchmark': -12.3, 'Best Case': -3.2, 'Worst Case': -15.5},
                    "Geopolitical Crisis (-15%)": {'Portfolio': -10.5, 'Benchmark': -15.3, 'Best Case': -5.2, 'Worst Case': -20.5},
                    "Technology Bubble (-25%)": {'Portfolio': -15.5, 'Benchmark': -25.3, 'Best Case': -8.2, 'Worst Case': -30.5},
                    "Economic Boom (+40%)": {'Portfolio': 28.5, 'Benchmark': 40.0, 'Best Case': 45.2, 'Worst Case': 15.5}
                }

                impact_data = scenario_impacts.get(scenario, scenario_impacts["Recession (-30% market)"])

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("#### 📊 Impact Comparison")
                    import pandas as pd
                    df_scenario = pd.DataFrame(list(impact_data.items()), columns=['Category', 'Impact %'])
                    st.bar_chart(data=df_scenario.set_index('Category'))

                with col2:
                    st.markdown("#### 💰 Portfolio Value Impact")
                    portfolio = get_sample_portfolio(selected_client)
                    net_worth = portfolio['net_worth']

                    portfolio_impact = impact_data['Portfolio']
                    new_value = net_worth * (1 + portfolio_impact/100)
                    change = new_value - net_worth

                    st.metric("Current Net Worth", f"${net_worth:,.0f}")
                    st.metric("Projected Net Worth", f"${new_value:,.0f}", delta=f"${change:,.0f}")

                st.markdown("---")
                st.markdown("#### 📋 Recommended Actions")

                if portfolio_impact < 0:
                    st.warning(f"⚠️ **Downside Protection Needed**")
                    st.write("""
                    - Consider increasing cash reserves
                    - Review and potentially increase bond allocation
                    - Implement stop-loss strategies
                    - Diversify into defensive sectors
                    """)
                else:
                    st.success(f"✅ **Upside Opportunity**")
                    st.write("""
                    - Consider rebalancing to capture gains
                    - Review asset allocation targets
                    - Take profits on high-performing assets
                    - Maintain diversification
                    """)

        with risk_tabs[3]:
            st.markdown("### 📊 Risk Tolerance Assessment")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Current Assessment:**")
                st.info(f"**Current Risk Tolerance:** {client_data['risk_tolerance']}")

                # Display risk score
                risk_scores = {"Conservative": 30, "Moderate": 60, "Aggressive": 90}
                current_score = risk_scores.get(client_data['risk_tolerance'], 60)
                st.progress(current_score/100)
                st.write(f"Risk Score: {current_score}/100")

            with col2:
                st.write("**Update Assessment:**")
                st.write("Answer the questions below to recalculate your risk profile")

            st.markdown("---")
            st.markdown("#### Risk Tolerance Questionnaire")

            q1 = st.radio(
                "1️⃣ How would you react to a 20% portfolio loss?",
                ["😰 Very Concerned - Sell immediately", "😐 Moderately Concerned - Review strategy", "😎 Not Concerned - Buy more"],
                key="q1_loss"
            )

            q2 = st.radio(
                "2️⃣ What is your investment time horizon?",
                ["⏱️ Less than 3 years", "📅 3-10 years", "🎯 10+ years"],
                key="q2_horizon"
            )

            q3 = st.radio(
                "3️⃣ What is your primary investment goal?",
                ["🛡️ Capital Preservation", "📊 Balanced Growth", "🚀 Maximum Returns"],
                key="q3_goal"
            )

            q4 = st.slider(
                "4️⃣ What percentage of your portfolio would you invest in stocks?",
                0, 100, 60, 5,
                key="q4_stocks"
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button("🔄 Calculate Risk Profile", key="btn_risk_tolerance"):
                    # Calculate new risk score
                    score = 0

                    # Question 1
                    if "Not Concerned" in q1:
                        score += 30
                    elif "Moderately" in q1:
                        score += 15

                    # Question 2
                    if "10+" in q2:
                        score += 30
                    elif "3-10" in q2:
                        score += 20
                    else:
                        score += 5

                    # Question 3
                    if "Maximum" in q3:
                        score += 30
                    elif "Balanced" in q3:
                        score += 20
                    else:
                        score += 5

                    # Question 4
                    score += q4 * 0.1

                    # Determine category
                    if score >= 70:
                        category = "Aggressive"
                        color = "🔴"
                    elif score >= 40:
                        category = "Moderate"
                        color = "🟡"
                    else:
                        category = "Conservative"
                        color = "🟢"

                    st.success(f"✅ **New Risk Profile: {color} {category}**")
                    st.metric("Updated Risk Score", f"{score:.0f}/100")

                    st.markdown("---")
                    st.markdown("#### Recommended Allocation")

                    if category == "Aggressive":
                        st.write("""
                        - 🔴 Stocks: 80-90%
                        - 🟡 Bonds: 10-15%
                        - 🟢 Cash: 0-5%
                        """)
                    elif category == "Moderate":
                        st.write("""
                        - 🔴 Stocks: 60-70%
                        - 🟡 Bonds: 25-30%
                        - 🟢 Cash: 5-10%
                        """)
                    else:
                        st.write("""
                        - 🔴 Stocks: 30-40%
                        - 🟡 Bonds: 50-60%
                        - 🟢 Cash: 10-20%
                        """)

            with col2:
                if st.button("💾 Save Profile", key="btn_save_profile"):
                    st.success("✅ Risk profile saved successfully!")
                    st.balloons()

        with risk_tabs[4]:
            st.markdown("### 🛡️ Hedge Strategies")

            st.write("**Select protective strategies to implement:**")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### 📉 Downside Protection")
                hedge1 = st.checkbox("Put Options (1-2% allocation)", key="hedge_puts", help="Protection against market decline")
                hedge2 = st.checkbox("Bond Ladder (enhance stability)", key="hedge_bonds", help="Reduce volatility through fixed income")
                hedge3 = st.checkbox("Stop-Loss Orders", key="hedge_stoploss", help="Automatic sell triggers")
                hedge4 = st.checkbox("Inverse ETFs (5% max)", key="hedge_inverse", help="Profit from market decline")

            with col2:
                st.markdown("#### 📊 Diversification Strategies")
                hedge5 = st.checkbox("Diversify to Commodities", key="hedge_commodities", help="Add gold, oil, etc.")
                hedge6 = st.checkbox("Increase Cash Position (10-15%)", key="hedge_cash", help="Liquidity buffer")
                hedge7 = st.checkbox("Sector Rotation Strategy", key="hedge_rotation", help="Dynamic sector allocation")
                hedge8 = st.checkbox("International Diversification", key="hedge_intl", help="Geographic spread")

            st.markdown("---")

            # Advanced options
            with st.expander("⚙️ Advanced Hedging Options"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Options Strategy:**")
                    option_type = st.selectbox("Select Option Type",
                        ["Protective Puts", "Covered Calls", "Collar Strategy", "Iron Condor"],
                        key="option_type"
                    )

                with col2:
                    st.write("**Allocation:**")
                    hedge_allocation = st.slider("Hedge Allocation %", 0, 20, 5, key="hedge_alloc")

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("🔍 Simulate Hedge Impact", key="btn_simulate_hedge"):
                    selected_count = sum([hedge1, hedge2, hedge3, hedge4, hedge5, hedge6, hedge7, hedge8])

                    if selected_count == 0:
                        st.warning("⚠️ Please select at least one hedge strategy")
                    else:
                        with st.spinner("Simulating hedge impact..."):
                            import time
                            time.sleep(1)

                        # Calculate protection level
                        protection_level = min(selected_count * 3, 25)

                        st.success(f"✅ Simulation Complete!")
                        st.info(f"**Downside Protection:** Up to -{protection_level}%")

                        # Show impact metrics
                        st.markdown("**Impact Metrics:**")
                        col_m1, col_m2, col_m3 = st.columns(3)
                        with col_m1:
                            st.metric("Protection Level", f"{protection_level}%")
                        with col_m2:
                            st.metric("Cost", f"{hedge_allocation * 0.3:.1f}% annually")
                        with col_m3:
                            st.metric("Volatility Reduction", f"{selected_count * 2}%")

            with col2:
                if st.button("✅ Apply Hedging Strategy", key="btn_apply_hedge"):
                    selected_count = sum([hedge1, hedge2, hedge3, hedge4, hedge5, hedge6, hedge7, hedge8])

                    if selected_count == 0:
                        st.error("❌ Please select at least one hedge strategy")
                    else:
                        st.success("✅ Hedging strategies applied to portfolio!")
                        st.balloons()

                        st.write(f"**Applied {selected_count} hedge strategies:**")
                        if hedge1:
                            st.write("- ✅ Put Options activated")
                        if hedge2:
                            st.write("- ✅ Bond Ladder implemented")
                        if hedge3:
                            st.write("- ✅ Stop-Loss Orders set")
                        if hedge4:
                            st.write("- ✅ Inverse ETFs added")
                        if hedge5:
                            st.write("- ✅ Commodity allocation increased")
                        if hedge6:
                            st.write("- ✅ Cash position increased")
                        if hedge7:
                            st.write("- ✅ Sector rotation activated")
                        if hedge8:
                            st.write("- ✅ International diversification expanded")

            with col3:
                if st.button("📊 Generate Hedge Report", key="btn_hedge_report"):
                    st.info("📄 Hedge Strategy Report Generated")
                    st.download_button(
                        label="📥 Download Report",
                        data="Hedge Strategy Report Data",
                        file_name="hedge_strategy_report.pdf",
                        mime="application/pdf",
                        key="download_hedge_report"
                    )


def run_api_server():
    """Launch the API server"""
    try:
        logger.info("Starting API server...")
        api_app = "api:app"  # Assuming FastAPI app is in api.py as 'app'

        print("Starting API server on http://localhost:8000")
        print("Press Ctrl+C to stop the server")

        subprocess.run(
            [
                sys.executable,
                "-m",
                "uvicorn",
                api_app,
                "--host",
                "0.0.0.0",
                "--port",
                "8000",
                "--reload"
            ],
            check=True
        )
    except FileNotFoundError:
        logger.error("Uvicorn is not installed")
        print("Error: Uvicorn is not installed. Install it with: pip install uvicorn")
    except subprocess.CalledProcessError as e:
        logger.error(f"API server exited with error code {e.returncode}")
        print(f"Error: API server exited with code {e.returncode}")
    except KeyboardInterrupt:
        logger.info("API server stopped by user")
        print("\nAPI server stopped.")
    except Exception as e:
        logger.error(f"Failed to start API server: {e}")
        print(f"Error: Failed to start API server: {e}")


def run_cli():
    """Run command-line interface"""
    logger.info("Starting CLI interface")
    print("\n" + "="*50)
    print("Financial Intelligence & Investment Planning System")
    print("="*50)

    while True:
        print("\nMain Menu:")
        print("1. Portfolio Assessment")
        print("2. Investment Strategy")
        print("3. Financial Report")
        print("4. Get Recommendations")
        print("5. Exit")

        try:
            choice = input("\nSelect an option (1-5): ").strip()

            if choice == "1":
                client_id = input("Enter Client ID: ").strip()
                if not client_id:
                    print("Error: Client ID cannot be empty")
                    logger.warning("Invalid client ID input")
                    continue
                print(f"\nProcessing portfolio assessment for client {client_id}...")
                logger.info(f"Portfolio assessment requested for client {client_id}")

                # Get client portfolio data
                portfolio_data = get_sample_portfolio(client_id)

                # Import orchestrator
                from agents.orchestrator import orchestrator

                try:
                    # Call portfolio assessment agent
                    assessment = orchestrator.assess_portfolio(portfolio_data)

                    # Display results
                    print("\n" + "="*60)
                    print(f"Portfolio Assessment for {client_id}")
                    print("="*60)
                    print(f"\nTotal Assets: ${portfolio_data['total_assets']:,}")
                    print(f"Total Liabilities: ${portfolio_data['total_liabilities']:,}")
                    print(f"Net Worth: ${portfolio_data['net_worth']:,}")
                    print(f"\nHoldings:")
                    for holding in portfolio_data['holdings']:
                        print(f"  - {holding['asset']}: ${holding['value']:,} ({holding['percentage']}%)")
                    print(f"\nAssessment Summary:")
                    print(str(assessment))
                    print("="*60 + "\n")
                except Exception as e:
                    logger.error(f"Error in portfolio assessment: {e}")
                    print(f"Error: Failed to complete portfolio assessment - {e}")

            elif choice == "2":
                client_id = input("Enter Client ID: ").strip()
                if not client_id:
                    print("Error: Client ID cannot be empty")
                    logger.warning("Invalid client ID input")
                    continue
                print(f"\nGenerating investment strategy for client {client_id}...")
                logger.info(f"Investment strategy requested for client {client_id}")

                # Get client data
                client_data = get_sample_client_data(client_id)

                # Import orchestrator
                from agents.orchestrator import orchestrator

                try:
                    # Call investment strategy agent
                    strategy = orchestrator.get_investment_strategy(client_data)

                    # Display results
                    print("\n" + "="*60)
                    print(f"Investment Strategy for {client_data['name']}")
                    print("="*60)
                    print(f"\nClient Profile:")
                    print(f"  Age: {client_data['age']}")
                    print(f"  Risk Tolerance: {client_data['risk_tolerance']}")
                    print(f"  Investment Goal: {client_data['investment_goal']}")
                    print(f"  Annual Income: ${client_data['annual_income']:,}")
                    print(f"\nRecommended Strategy:")
                    print(str(strategy))
                    print("="*60 + "\n")
                except Exception as e:
                    logger.error(f"Error in investment strategy: {e}")
                    print(f"Error: Failed to generate investment strategy - {e}")

            elif choice == "3":
                client_id = input("Enter Client ID: ").strip()
                if not client_id:
                    print("Error: Client ID cannot be empty")
                    logger.warning("Invalid client ID input")
                    continue
                print(f"\nGenerating financial report for client {client_id}...")
                logger.info(f"Financial report requested for client {client_id}")

                # Get client data
                client_data = get_sample_client_data(client_id)
                portfolio_data = get_sample_portfolio(client_id)

                # Import orchestrator
                from agents.orchestrator import orchestrator

                try:
                    # Call progress agent for financial report
                    progress = orchestrator.get_financial_progress(client_data)

                    # Display comprehensive report
                    print("\n" + "="*60)
                    print(f"Financial Report for {client_data['name']}")
                    print("="*60)
                    print(f"\nClient Information:")
                    print(f"  Name: {client_data['name']}")
                    print(f"  Age: {client_data['age']}")
                    print(f"  Occupation: {client_data['occupation']}")
                    print(f"  Email: {client_data['email']}")

                    print(f"\nFinancial Summary:")
                    print(f"  Annual Income: ${client_data['annual_income']:,}")
                    print(f"  Total Assets: ${portfolio_data['total_assets']:,}")
                    print(f"  Total Liabilities: ${portfolio_data['total_liabilities']:,}")
                    print(f"  Net Worth: ${portfolio_data['net_worth']:,}")

                    print(f"\nInvestment Profile:")
                    print(f"  Investment Goal: {client_data['investment_goal']}")
                    print(f"  Risk Tolerance: {client_data['risk_tolerance']}")

                    print(f"\nProgress Analysis:")
                    print(str(progress))
                    print("="*60 + "\n")
                except Exception as e:
                    logger.error(f"Error in financial report: {e}")
                    print(f"Error: Failed to generate financial report - {e}")

            elif choice == "4":
                client_id = input("Enter Client ID: ").strip()
                if not client_id:
                    print("Error: Client ID cannot be empty")
                    logger.warning("Invalid client ID input")
                    continue
                print(f"\nGenerating recommendations for client {client_id}...")
                logger.info(f"Recommendations requested for client {client_id}")

                # Get client data
                client_data = get_sample_client_data(client_id)
                portfolio_data = get_sample_portfolio(client_id)

                # Combine data for comprehensive recommendations
                full_client_data = {**client_data, **portfolio_data}

                # Import orchestrator
                from agents.orchestrator import orchestrator

                try:
                    # Call recommendation agent
                    recommendations = orchestrator.get_financial_recommendations(full_client_data)

                    # Display results
                    print("\n" + "="*60)
                    print(f"Financial Recommendations for {client_data['name']}")
                    print("="*60)
                    print(f"\nClient: {client_data['name']} (Age {client_data['age']})")
                    print(f"Risk Profile: {client_data['risk_tolerance']}")
                    print(f"Investment Goal: {client_data['investment_goal']}")
                    print(f"\nNet Worth: ${portfolio_data['net_worth']:,}")

                    print(f"\nPersonalized Recommendations:")
                    print(str(recommendations))
                    print("="*60 + "\n")
                except Exception as e:
                    logger.error(f"Error in recommendations: {e}")
                    print(f"Error: Failed to generate recommendations - {e}")

            elif choice == "5":
                print("\nExiting... Thank you!")
                logger.info("CLI interface closed by user")
                break

            else:
                print("Invalid option. Please select 1-5.")

        except KeyboardInterrupt:
            print("\n\nExiting... Thank you!")
            logger.info("CLI interface interrupted by user")
            break
        except Exception as e:
            logger.error(f"Error in CLI: {e}")
            print(f"An error occurred: {e}")


def main():
    """Main entry point"""
    # Check if running under Streamlit
    if STREAMLIT_AVAILABLE:
        try:
            if st.runtime.exists():
                # Running under Streamlit - render the UI
                render_streamlit_ui()
                return
        except:
            # If runtime check fails, continue to CLI argument parsing
            pass

    # Running as regular Python script - parse arguments
    parser = argparse.ArgumentParser(
        description="Financial Intelligence & Investment Planning System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  streamlit run main.py               # Launch Streamlit UI (recommended)
  python main.py --cli                # Launch CLI interface
  python main.py --api                # Launch API server
  python main.py --version            # Show version
  python main.py -v                   # Verbose logging
        """
    )

    parser.add_argument(
        "--api",
        action="store_true",
        help="Launch the API server"
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Launch the CLI interface"
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Set logging level based on verbose flag
    if args.verbose:
        logger.setLevel("DEBUG")
        logger.debug("Verbose logging enabled")

    # Determine which interface to launch
    try:
        if args.api:
            run_api_server()
        elif args.cli:
            run_cli()
        else:
            # Default to CLI if no specific option
            print("Usage: python main.py [OPTIONS]")
            print("\nTo launch Streamlit UI:")
            print("  streamlit run main.py")
            print("\nOther options:")
            parser.print_help()
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        print("\n\nApplication stopped.")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Critical error: {e}")
        print(f"Critical error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
