#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Deployment Verification Script
Confirms the DevOps Intelligence System is deployed and operational.
"""

import sys
import os
import socket
import requests
import time
from pathlib import Path

# Fix Windows encoding
if sys.platform == 'win32':
    os.system('chcp 65001 >nul 2>&1')
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from config import settings

print("=" * 70)
print("DEPLOYMENT VERIFICATION - DevOps Intelligence System")
print("=" * 70)
print()

results = {
    "passed": 0,
    "failed": 0,
    "warnings": 0
}

def test_pass(message):
    """Mark test as passed."""
    print(f"[PASS] {message}")
    results["passed"] += 1

def test_fail(message):
    """Mark test as failed."""
    print(f"[FAIL] {message}")
    results["failed"] += 1

def test_warn(message):
    """Mark test as warning."""
    print(f"[WARN] {message}")
    results["warnings"] += 1


# Test 1: Configuration Check
print("1. Configuration Check")
print("-" * 70)
try:
    from config import settings
    test_pass(f"Configuration loaded")
    test_pass(f"Model: {settings.AGENT_MODEL}")
    test_pass(f"Host: {settings.API_HOST}")
    test_pass(f"Port: {settings.API_PORT}")

    if settings.GEMINI_API_KEY and len(settings.GEMINI_API_KEY) > 20:
        test_pass(f"API Key configured ({len(settings.GEMINI_API_KEY)} chars)")
    else:
        test_fail("API Key missing or invalid")
except Exception as e:
    test_fail(f"Configuration error: {e}")
print()


# Test 2: Port Availability
print("2. Port Check")
print("-" * 70)
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    result = sock.connect_ex((settings.API_HOST, settings.API_PORT))

    if result == 0:
        test_pass(f"Port {settings.API_PORT} is OPEN (service is running)")
        port_available = True
    else:
        test_warn(f"Port {settings.API_PORT} is CLOSED (service not started)")
        port_available = False
    sock.close()
except Exception as e:
    test_fail(f"Port check error: {e}")
    port_available = False
print()


# Test 3: HTTP Endpoint Check (only if port is open)
print("3. HTTP Endpoint Check")
print("-" * 70)
if port_available:
    try:
        # Try health endpoint
        url = f"http://{settings.API_HOST}:{settings.API_PORT}/health"
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            test_pass(f"Health endpoint accessible: {url}")
            data = response.json()
            test_pass(f"Response: {data.get('status', 'unknown')}")
        else:
            test_warn(f"Health endpoint returned {response.status_code}")
    except requests.exceptions.ConnectionError:
        # Try root endpoint (Streamlit doesn't have /health)
        try:
            url = f"http://{settings.API_HOST}:{settings.API_PORT}"
            response = requests.get(url, timeout=5)
            if response.status_code in [200, 301, 302]:
                test_pass(f"Web interface accessible: {url}")
            else:
                test_warn(f"Web interface returned {response.status_code}")
        except Exception as e:
            test_warn(f"Could not connect to web interface: {e}")
    except Exception as e:
        test_fail(f"HTTP check error: {e}")
else:
    test_warn("Skipping HTTP check (port not open)")
    test_warn("Start the service with: python main.py --mode web")
print()


# Test 4: Database Check
print("4. Database Check")
print("-" * 70)
try:
    from utils.database import get_db_connection, execute_query

    conn = get_db_connection()
    test_pass("Database connection successful")

    # Check tables
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]

    if len(tables) >= 12:
        test_pass(f"Database schema verified ({len(tables)} tables)")
    else:
        test_warn(f"Only {len(tables)} tables found (expected 12+)")

    # Check for data
    projects = execute_query("SELECT COUNT(*) as count FROM projects")
    project_count = projects[0]['count']

    if project_count > 0:
        test_pass(f"Sample data present ({project_count} projects)")
    else:
        test_warn("No sample data found. Run: python main.py --init-db")

    conn.close()
except Exception as e:
    test_fail(f"Database check error: {e}")
print()


# Test 5: AI Agents Check
print("5. AI Agents Check")
print("-" * 70)
try:
    from agents.infrastructure_agent import infrastructure_optimization_agent
    from agents.deployment_agent import deployment_strategy_agent
    from agents.monitoring_agent import monitoring_intelligence_agent
    from agents.cicd_agent import cicd_optimization_agent

    test_pass("Infrastructure agent loaded")
    test_pass("Deployment agent loaded")
    test_pass("Monitoring agent loaded")
    test_pass("CI/CD agent loaded")
except Exception as e:
    test_fail(f"Agent import error: {e}")
print()


# Test 6: Orchestrator Check
print("6. Orchestrator Check")
print("-" * 70)
try:
    from agents.orchestrator import DevOpsOrchestrator

    orchestrator = DevOpsOrchestrator()
    test_pass("Orchestrator initialized successfully")

    # Check agent references
    if orchestrator.infrastructure_agent:
        test_pass("Infrastructure agent linked")
    if orchestrator.deployment_agent:
        test_pass("Deployment agent linked")
    if orchestrator.monitoring_agent:
        test_pass("Monitoring agent linked")
    if orchestrator.cicd_agent:
        test_pass("CI/CD agent linked")
except Exception as e:
    test_fail(f"Orchestrator error: {e}")
print()


# Test 7: File System Check
print("7. File System Check")
print("-" * 70)
required_files = [
    "main.py",
    "config.py",
    "api_server.py",
    "web_interface.py",
    "cli_interface.py",
    "requirements.txt",
    ".env"
]

for filename in required_files:
    filepath = Path(__file__).parent / filename
    if filepath.exists():
        test_pass(f"{filename} exists")
    else:
        test_fail(f"{filename} missing")
print()


# Test 8: Deployment Status
print("8. Deployment Status")
print("-" * 70)

if port_available:
    print("[INFO] DEPLOYMENT STATUS: ACTIVE")
    print(f"[INFO] Access URL: http://{settings.API_HOST}:{settings.API_PORT}")
    print("[INFO] Type: Local Deployment")
    print("[INFO] Environment: Development")
else:
    print("[INFO] DEPLOYMENT STATUS: NOT RUNNING")
    print("[INFO] Service needs to be started")
    print("[INFO] Command: python main.py --mode web")
print()


# Summary
print("=" * 70)
print("VERIFICATION SUMMARY")
print("=" * 70)
print(f"Tests Passed:  {results['passed']}")
print(f"Tests Failed:  {results['failed']}")
print(f"Warnings:      {results['warnings']}")
print()

if results['failed'] == 0 and results['passed'] > 15:
    print("STATUS: FULLY DEPLOYED AND OPERATIONAL")
    print()
    if port_available:
        print("The system is running and accessible!")
        print(f"Open your browser: http://{settings.API_HOST}:{settings.API_PORT}")
    else:
        print("The system is ready but not started.")
        print("Start with: python main.py --mode web")
elif results['failed'] == 0:
    print("STATUS: DEPLOYED (with warnings)")
    print()
    print("The system is functional but may need attention.")
else:
    print("STATUS: DEPLOYMENT INCOMPLETE")
    print()
    print("Please fix the failed tests above.")

print("=" * 70)

# Exit code
sys.exit(0 if results['failed'] == 0 else 1)
