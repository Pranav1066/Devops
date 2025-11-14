#!/bin/bash

# Test execution script for DevOps Intelligence System

echo "========================================"
echo "DevOps Intelligence System - Test Suite"
echo "========================================"
echo ""

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "Error: pytest is not installed"
    echo "Install with: pip install pytest pytest-html pytest-cov"
    exit 1
fi

# Run tests with coverage
echo "Running tests with coverage..."
pytest tests.py \
    -v \
    --tb=short \
    --html=test_report.html \
    --self-contained-html \
    --cov=../Project \
    --cov-report=html \
    --cov-report=term

echo ""
echo "========================================"
echo "Test execution complete!"
echo "HTML Report: test_report.html"
echo "Coverage Report: htmlcov/index.html"
echo "========================================"
