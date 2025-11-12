"""
Input validation utilities for the Wealth Intelligence System.
Ensures data integrity and prevents invalid data from entering the system.
"""

import re
from typing import Dict, Any, Tuple
from datetime import datetime
from .logger import setup_logger

logger = setup_logger(__name__)


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email:
        return False, "Email is required"

    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format"

    return True, ""


def validate_client_data(client_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate client profile data.

    Args:
        client_data: Dictionary containing client information

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['name', 'email']

    # Check required fields
    for field in required_fields:
        if field not in client_data or not client_data[field]:
            return False, f"Missing required field: {field}"

    # Validate email
    is_valid, error = validate_email(client_data['email'])
    if not is_valid:
        return False, error

    # Validate client type
    valid_types = ['individual', 'family', 'trust', 'foundation']
    if 'client_type' in client_data:
        if client_data['client_type'] not in valid_types:
            return False, f"Invalid client_type. Must be one of: {', '.join(valid_types)}"

    # Validate risk tolerance
    valid_risk_levels = ['conservative', 'moderate', 'aggressive', 'ultra_aggressive']
    if 'risk_tolerance' in client_data:
        if client_data['risk_tolerance'] not in valid_risk_levels:
            return False, f"Invalid risk_tolerance. Must be one of: {', '.join(valid_risk_levels)}"

    # Validate net worth if provided
    if 'net_worth' in client_data:
        is_valid, error = validate_numeric(client_data['net_worth'], min_val=0)
        if not is_valid:
            return False, f"Invalid net_worth: {error}"

    return True, ""


def validate_wealth_data(wealth_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate wealth holdings data.

    Args:
        wealth_data: Dictionary containing wealth holding information

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['client_id', 'asset_category', 'asset_type', 'current_value']

    # Check required fields
    for field in required_fields:
        if field not in wealth_data or wealth_data[field] is None:
            return False, f"Missing required field: {field}"

    # Validate asset category
    valid_categories = [
        'real_estate', 'business_interests', 'collectibles', 'luxury_assets',
        'intellectual_property', 'private_equity', 'hedge_funds', 'cash_equivalents'
    ]
    if wealth_data['asset_category'] not in valid_categories:
        return False, f"Invalid asset_category. Must be one of: {', '.join(valid_categories)}"

    # Validate current value
    is_valid, error = validate_numeric(wealth_data['current_value'], min_val=0)
    if not is_valid:
        return False, f"Invalid current_value: {error}"

    # Validate acquisition cost if provided
    if 'acquisition_cost' in wealth_data and wealth_data['acquisition_cost'] is not None:
        is_valid, error = validate_numeric(wealth_data['acquisition_cost'], min_val=0)
        if not is_valid:
            return False, f"Invalid acquisition_cost: {error}"

    # Validate liquidity tier
    valid_liquidity = ['high', 'medium', 'low', 'illiquid']
    if 'liquidity_tier' in wealth_data:
        if wealth_data['liquidity_tier'] not in valid_liquidity:
            return False, f"Invalid liquidity_tier. Must be one of: {', '.join(valid_liquidity)}"

    return True, ""


def validate_investment_data(investment_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate investment portfolio data.

    Args:
        investment_data: Dictionary containing investment information

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['client_id', 'portfolio_name', 'asset_class', 'current_value']

    # Check required fields
    for field in required_fields:
        if field not in investment_data or investment_data[field] is None:
            return False, f"Missing required field: {field}"

    # Validate asset class
    valid_classes = [
        'equities', 'fixed_income', 'alternatives', 'commodities',
        'real_assets', 'cash', 'cryptocurrency', 'derivatives'
    ]
    if investment_data['asset_class'] not in valid_classes:
        return False, f"Invalid asset_class. Must be one of: {', '.join(valid_classes)}"

    # Validate current value
    is_valid, error = validate_numeric(investment_data['current_value'], min_val=0)
    if not is_valid:
        return False, f"Invalid current_value: {error}"

    # Validate allocation percentage if provided
    if 'allocation_percentage' in investment_data and investment_data['allocation_percentage'] is not None:
        is_valid, error = validate_numeric(
            investment_data['allocation_percentage'],
            min_val=0,
            max_val=100
        )
        if not is_valid:
            return False, f"Invalid allocation_percentage: {error}"

    return True, ""


def validate_wealth_goal(goal_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate wealth goal data.

    Args:
        goal_data: Dictionary containing wealth goal information

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['client_id', 'goal_name', 'target_amount']

    # Check required fields
    for field in required_fields:
        if field not in goal_data or not goal_data[field]:
            return False, f"Missing required field: {field}"

    # Validate target amount
    is_valid, error = validate_numeric(goal_data['target_amount'], min_val=0)
    if not is_valid:
        return False, f"Invalid target_amount: {error}"

    # Validate current amount if provided
    if 'current_amount' in goal_data and goal_data['current_amount'] is not None:
        is_valid, error = validate_numeric(goal_data['current_amount'], min_val=0)
        if not is_valid:
            return False, f"Invalid current_amount: {error}"

    # Validate goal category
    valid_categories = [
        'wealth_preservation', 'wealth_growth', 'legacy_planning',
        'philanthropy', 'tax_optimization', 'retirement', 'education'
    ]
    if 'goal_category' in goal_data:
        if goal_data['goal_category'] not in valid_categories:
            return False, f"Invalid goal_category. Must be one of: {', '.join(valid_categories)}"

    # Validate priority
    valid_priorities = ['low', 'medium', 'high', 'critical']
    if 'priority' in goal_data:
        if goal_data['priority'] not in valid_priorities:
            return False, f"Invalid priority. Must be one of: {', '.join(valid_priorities)}"

    return True, ""


def validate_numeric(
    value: Any,
    min_val: float = None,
    max_val: float = None
) -> Tuple[bool, str]:
    """
    Validate numeric value and range.

    Args:
        value: Value to validate
        min_val: Minimum allowed value (optional)
        max_val: Maximum allowed value (optional)

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        num_value = float(value)
    except (ValueError, TypeError):
        return False, "Value must be numeric"

    if min_val is not None and num_value < min_val:
        return False, f"Value must be >= {min_val}"

    if max_val is not None and num_value > max_val:
        return False, f"Value must be <= {max_val}"

    return True, ""


def validate_date(date_str: str) -> Tuple[bool, str]:
    """
    Validate date string format (YYYY-MM-DD).

    Args:
        date_str: Date string to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not date_str:
        return False, "Date is required"

    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True, ""
    except ValueError:
        return False, "Invalid date format. Use YYYY-MM-DD"
