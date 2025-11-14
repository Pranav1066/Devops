"""
Validation utilities for DevOps Intelligence System.
Provides input validation for various DevOps entities.
"""

import re
from typing import Dict, Any, List
from urllib.parse import urlparse


def validate_email(email: str) -> bool:
    """
    Validate email address format.

    Args:
        email: Email address to validate

    Returns:
        True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_hostname(hostname: str) -> bool:
    """
    Validate hostname format.

    Args:
        hostname: Hostname to validate

    Returns:
        True if valid, False otherwise
    """
    if len(hostname) > 255:
        return False

    # Remove trailing dot if present
    if hostname.endswith('.'):
        hostname = hostname[:-1]

    pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$'
    return bool(re.match(pattern, hostname))


def validate_ip_address(ip: str) -> bool:
    """
    Validate IPv4 address format.

    Args:
        ip: IP address to validate

    Returns:
        True if valid, False otherwise
    """
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False

    octets = ip.split('.')
    return all(0 <= int(octet) <= 255 for octet in octets)


def validate_port(port: int) -> bool:
    """
    Validate port number.

    Args:
        port: Port number to validate

    Returns:
        True if valid, False otherwise
    """
    return isinstance(port, int) and 1 <= port <= 65535


def validate_url(url: str) -> bool:
    """
    Validate URL format.

    Args:
        url: URL to validate

    Returns:
        True if valid, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def validate_docker_image(image: str) -> bool:
    """
    Validate Docker image name format.

    Args:
        image: Docker image name to validate

    Returns:
        True if valid, False otherwise
    """
    # Pattern: [registry/][namespace/]repository[:tag|@digest]
    pattern = r'^([a-z0-9.-]+/)?([a-z0-9._-]+/)?[a-z0-9._-]+(:[a-z0-9._-]+|@sha256:[a-f0-9]{64})?$'
    return bool(re.match(pattern, image.lower()))


def validate_kubernetes_name(name: str) -> bool:
    """
    Validate Kubernetes resource name.

    Args:
        name: Resource name to validate

    Returns:
        True if valid, False otherwise
    """
    # Must be lowercase alphanumeric, dash, or dot
    # Must start and end with alphanumeric
    # Max 253 characters
    if len(name) > 253:
        return False

    pattern = r'^[a-z0-9]([-a-z0-9]*[a-z0-9])?(\.[a-z0-9]([-a-z0-9]*[a-z0-9])?)*$'
    return bool(re.match(pattern, name))


def validate_project_data(data: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate project data structure.

    Args:
        data: Project data dictionary

    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []

    # Required fields
    required_fields = ["name", "team_name", "repository_url"]
    for field in required_fields:
        if field not in data or not data[field]:
            errors.append(f"Missing required field: {field}")

    # Validate URL if present
    if "repository_url" in data and data["repository_url"]:
        if not validate_url(data["repository_url"]):
            errors.append("Invalid repository URL format")

    return (len(errors) == 0, errors)


def validate_infrastructure_data(data: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate infrastructure data structure.

    Args:
        data: Infrastructure data dictionary

    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []

    # Required fields
    required_fields = ["name", "cloud_provider", "environment"]
    for field in required_fields:
        if field not in data or not data[field]:
            errors.append(f"Missing required field: {field}")

    # Validate cloud provider
    valid_providers = ["AWS", "Azure", "GCP", "On-Premise", "Hybrid"]
    if "cloud_provider" in data and data["cloud_provider"] not in valid_providers:
        errors.append(f"Invalid cloud provider. Must be one of: {', '.join(valid_providers)}")

    # Validate environment
    valid_environments = ["development", "staging", "production", "testing"]
    if "environment" in data and data["environment"] not in valid_environments:
        errors.append(f"Invalid environment. Must be one of: {', '.join(valid_environments)}")

    return (len(errors) == 0, errors)


def validate_deployment_data(data: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate deployment data structure.

    Args:
        data: Deployment data dictionary

    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []

    # Required fields
    required_fields = ["project_id", "environment", "version"]
    for field in required_fields:
        if field not in data or not data[field]:
            errors.append(f"Missing required field: {field}")

    # Validate status
    valid_statuses = ["pending", "in_progress", "success", "failed", "rolled_back"]
    if "status" in data and data["status"] not in valid_statuses:
        errors.append(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")

    return (len(errors) == 0, errors)


def validate_numeric_range(value: float, min_val: float = None, max_val: float = None) -> bool:
    """
    Validate numeric value is within range.

    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value

    Returns:
        True if valid, False otherwise
    """
    if not isinstance(value, (int, float)):
        return False

    if min_val is not None and value < min_val:
        return False

    if max_val is not None and value > max_val:
        return False

    return True
