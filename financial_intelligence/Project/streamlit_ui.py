"""
Streamlit UI for Financial Intelligence & Investment Planning System
Interactive dashboard for portfolio analysis, investment planning, and financial goal tracking
"""

import streamlit as st
from datetime import datetime
from pathlib import Path
import sys

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config import settings
from utils.logger import setup_logger
from agents.orchestrator import orchestrator

logger = setup_logger(__name__)


def set_page_config():
    """Set Streamlit page configuration"""
    st.set_page_config(
        page_title=settings.APP_NAME,
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def sidebar_navigation():
    """Create sidebar navigation"""
    st.sidebar.title(settings.APP_NAME)
    st.sidebar.write(f"Version {settings.APP_VERSION}")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Portfolio Analysis",
            "Investment Strategy",
            "Financial Progress",
            "Recommendations",
            "Settings"
        ]
    )

    return page


def page_dashboard():
    """Dashboard page"""
    st.title("💰 Financial Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Portfolio Value", "$500,000", "+5.2%")
    with col2:
        st.metric("Monthly Income", "$8,500", "+2.1%")
    with col3:
        st.metric("Savings Rate", "35%", "+1.5%")
    with col4:
        st.metric("Net Worth", "$750,000", "+8.3%")

    # TODO: Implement dashboard with key metrics
    # TODO: Add portfolio overview widget
    # TODO: Add goal progress widget
    # TODO: Add recent recommendations widget
    # TODO: Add market overview widget
    # TODO: Add data visualization charts

    st.info("Dashboard implementation coming soon")


def page_portfolio_analysis():
    """Portfolio Analysis page"""
    st.title("📊 Portfolio Analysis")

    st.markdown("### Analyze Your Investment Portfolio")

    with st.form("portfolio_form"):
        col1, col2 = st.columns(2)

        with col1:
            client_name = st.text_input("Client Name")
            portfolio_value = st.number_input("Total Portfolio Value", min_value=0.0)

        with col2:
            email = st.text_input("Email Address")
            num_holdings = st.number_input("Number of Holdings", min_value=1, max_value=50)

        st.markdown("#### Portfolio Holdings")

        holdings = []
        for i in range(min(int(num_holdings), 5)):  # Limit to 5 for UI
            col1, col2, col3 = st.columns(3)
            with col1:
                asset_type = st.selectbox(f"Asset Type {i+1}", ["Stock", "Bond", "ETF", "Real Estate", "Crypto"], key=f"asset_{i}")
            with col2:
                quantity = st.number_input(f"Quantity {i+1}", min_value=0.0, key=f"qty_{i}")
            with col3:
                value = st.number_input(f"Current Value {i+1}", min_value=0.0, key=f"val_{i}")

            if quantity > 0:
                holdings.append({
                    "asset_type": asset_type,
                    "quantity": quantity,
                    "value": value
                })

        submitted = st.form_submit_button("Analyze Portfolio")

        if submitted:
            if not client_name or not email:
                st.error("Please fill in all required fields")
            else:
                st.info("Portfolio analysis in progress...")
                # TODO: Call orchestrator.assess_portfolio() with holdings data
                # TODO: Display assessment results
                # TODO: Show recommendations

    st.markdown("---")
    st.markdown("### Recent Portfolio Analyses")
    st.info("No analyses found. Submit a portfolio above to get started.")


def page_investment_strategy():
    """Investment Strategy page"""
    st.title("🎯 Investment Strategy")

    st.markdown("### Get Your Personalized Investment Strategy")

    with st.form("strategy_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Financial Profile")
            current_age = st.number_input("Current Age", min_value=18, max_value=100)
            retirement_age = st.number_input("Target Retirement Age", min_value=current_age, max_value=100)
            annual_income = st.number_input("Annual Income", min_value=0.0)

        with col2:
            st.markdown("#### Financial Goals")
            goal_types = st.multiselect(
                "Financial Goals",
                ["Retirement", "Home Purchase", "Education", "Wealth Building", "Early Retirement"],
                default=["Retirement"]
            )

        st.markdown("#### Risk Preference")
        col1, col2 = st.columns(2)
        with col1:
            risk_tolerance = st.select_slider(
                "Risk Tolerance",
                options=["Very Conservative", "Conservative", "Moderate", "Aggressive", "Very Aggressive"]
            )
        with col2:
            time_horizon = st.select_slider(
                "Investment Time Horizon",
                options=["0-5 years", "5-10 years", "10-20 years", "20+ years"]
            )

        submitted = st.form_submit_button("Generate Strategy")

        if submitted:
            st.info("Generating your personalized investment strategy...")
            # TODO: Call orchestrator.get_investment_strategy()
            # TODO: Display asset allocation recommendation
            # TODO: Show implementation roadmap
            # TODO: Display risk management strategy

    st.markdown("---")
    st.markdown("### Strategy Recommendations")
    st.info("No strategies generated yet. Complete the form above to get started.")


def page_financial_progress():
    """Financial Progress page"""
    st.title("📈 Financial Progress")

    st.markdown("### Track Your Financial Goals")

    # TODO: Implement progress tracking dashboard
    # TODO: Show goal progress bars
    # TODO: Display savings trends
    # TODO: Show milestone achievements
    # TODO: Display net worth growth chart

    st.info("Financial progress tracking coming soon")


def page_recommendations():
    """Recommendations page"""
    st.title("💡 Financial Recommendations")

    st.markdown("### Personalized Financial Advice")

    client_id = st.text_input("Enter Your Client ID")

    if st.button("Get Recommendations"):
        if not client_id:
            st.error("Please enter a Client ID")
        else:
            st.info("Generating personalized recommendations...")
            # TODO: Call orchestrator.get_financial_recommendations()
            # TODO: Display recommendations organized by category
            # TODO: Show implementation timeline
            # TODO: Add approval workflow UI

    st.markdown("---")
    st.markdown("### Recent Recommendations")
    st.info("No recommendations yet. Enter your Client ID above to get started.")


def page_settings():
    """Settings page"""
    st.title("⚙️ Settings")

    st.markdown("### Application Settings")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Display Settings")
        theme = st.selectbox("Theme", ["Light", "Dark", "Auto"])
        currency = st.selectbox("Default Currency", ["USD", "EUR", "GBP", "CAD"])

    with col2:
        st.markdown("#### Notification Settings")
        email_notifications = st.checkbox("Enable Email Notifications", value=True)
        frequency = st.selectbox("Update Frequency", ["Daily", "Weekly", "Monthly"])

    st.markdown("#### API Configuration")
    api_enabled = st.checkbox("Enable API Access", value=True)
    if api_enabled:
        st.info(f"API available at: {settings.API_HOST}:{settings.API_PORT}")

    st.markdown("#### About")
    st.info(f"{settings.APP_NAME} v{settings.APP_VERSION}")
    st.write(f"Description: {settings.DESCRIPTION}")


def main():
    """Main Streamlit app"""
    set_page_config()

    page = sidebar_navigation()

    if page == "Dashboard":
        page_dashboard()
    elif page == "Portfolio Analysis":
        page_portfolio_analysis()
    elif page == "Investment Strategy":
        page_investment_strategy()
    elif page == "Financial Progress":
        page_financial_progress()
    elif page == "Recommendations":
        page_recommendations()
    elif page == "Settings":
        page_settings()

    # Footer
    st.markdown("---")
    st.markdown(f"*{settings.APP_NAME} - Powered by Agno & Gemini AI*")
    st.markdown(f"*For financial advice, consult a qualified financial advisor*")


if __name__ == "__main__":
    main()
