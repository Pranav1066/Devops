@echo off
REM Test execution script for DevOps Intelligence System (Windows)

echo ========================================
echo DevOps Intelligence System - Test Suite
echo ========================================
echo.

REM Check if pytest is installed
where pytest >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Error: pytest is not installed
    echo Install with: pip install pytest pytest-html pytest-cov
    exit /b 1
)

REM Run tests with coverage
echo Running tests with coverage...
pytest tests.py -v --tb=short --html=test_report.html --self-contained-html --cov=../Project --cov-report=html --cov-report=term

echo.
echo ========================================
echo Test execution complete!
echo HTML Report: test_report.html
echo Coverage Report: htmlcov/index.html
echo ========================================
pause
