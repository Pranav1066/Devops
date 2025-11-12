"""
Validators for Financial Intelligence System
"""

import re
from typing import Tuple
from .logger import setup_logger

logger = setup_logger(__name__)


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email format

    Args:
        email: Email address to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email format"


def validate_client_data(client_data: dict) -> Tuple[bool, str]:
    """
    Validate client data structure

    Args:
        client_data: Client data dictionary

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['name', 'email']

    for field in required_fields:
        if field not in client_data or not client_data[field]:
            return False, f"Missing required field: {field}"

    # Validate email
    is_valid, error = validate_email(client_data['email'])
    if not is_valid:
        return False, error

    # Validate name
    if len(client_data['name']) < 2:
        return False, "Name must be at least 2 characters"

    return True, ""


def validate_portfolio_data(portfolio_data: dict) -> Tuple[bool, str]:
    """
    Validate portfolio data structure

    Args:
        portfolio_data: Portfolio data dictionary

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['client_id', 'holdings']

    for field in required_fields:
        if field not in portfolio_data:
            return False, f"Missing required field: {field}"

    if not isinstance(portfolio_data['holdings'], list):
        return False, "Holdings must be a list"

    if len(portfolio_data['holdings']) == 0:
        return False, "Portfolio must have at least one holding"

    # Validate each holding
    for holding in portfolio_data['holdings']:
        if 'asset_type' not in holding or 'quantity' not in holding:
            return False, "Each holding must have asset_type and quantity"

        try:
            float(holding['quantity'])
        except (ValueError, TypeError):
            return False, "Quantity must be numeric"

    return True, ""


def validate_financial_goal(goal_data: dict) -> Tuple[bool, str]:
    """
    Validate financial goal data

    Args:
        goal_data: Goal data dictionary

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['client_id', 'goal_name', 'target_amount', 'target_date']

    for field in required_fields:
        if field not in goal_data:
            return False, f"Missing required field: {field}"

    try:
        float(goal_data['target_amount'])
    except (ValueError, TypeError):
        return False, "Target amount must be numeric"

    if float(goal_data['target_amount']) <= 0:
        return False, "Target amount must be positive"

    return True, ""


def validate_numeric(value, min_val=None, max_val=None) -> Tuple[bool, str]:
    """
    Validate numeric value with optional bounds

    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        num = float(value)
        if min_val is not None and num < min_val:
            return False, f"Value must be >= {min_val}"
        if max_val is not None and num > max_val:
            return False, f"Value must be <= {max_val}"
        return True, ""
    except (ValueError, TypeError):
        return False, "Value must be numeric"
