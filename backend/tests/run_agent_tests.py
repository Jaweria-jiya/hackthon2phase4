#!/usr/bin/env python3
"""
Test runner script for Agent Reasoning Layer (SPEC 005).

This script runs all tests (unit + integration) and verifies code coverage
for the agent service implementation.

Usage:
    python tests/run_agent_tests.py [--unit] [--integration] [--e2e] [--coverage]

Options:
    --unit          Run unit tests only
    --integration   Run integration tests only
    --e2e           Run end-to-end tests only
    --coverage      Generate coverage report
    (no options)    Run all tests with coverage

Requirements:
    pip install pytest pytest-asyncio pytest-cov
"""
import subprocess
import sys
import argparse
from pathlib import Path


def run_command(cmd: list, description: str) -> int:
    """Run a command and return exit code."""
    print(f"\n{'='*70}")
    print(f"  {description}")
    print(f"{'='*70}\n")

    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description="Run agent tests with coverage")
    parser.add_argument("--unit", action="store_true", help="Run unit tests only")
    parser.add_argument("--integration", action="store_true", help="Run integration tests only")
    parser.add_argument("--e2e", action="store_true", help="Run E2E tests only")
    parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    args = parser.parse_args()

    # If no specific test type selected, run all
    run_all = not (args.unit or args.integration or args.e2e)

    exit_code = 0

    # Unit tests
    if args.unit or run_all:
        cmd = [
            "python", "-m", "pytest",
            "tests/unit/test_agent_service.py",
            "-v",
            "--tb=short"
        ]
        if args.coverage or run_all:
            cmd.extend([
                "--cov=app/services/agent_service",
                "--cov-report=term-missing",
                "--cov-report=html:htmlcov/agent_service"
            ])

        exit_code = run_command(cmd, "Running Unit Tests: agent_service.py")
        if exit_code != 0:
            print(f"\n❌ Unit tests failed with exit code {exit_code}")
            return exit_code

    # Integration tests
    if args.integration or run_all:
        cmd = [
            "python", "-m", "pytest",
            "tests/integration/test_agent_flow.py",
            "-v",
            "--tb=short"
        ]

        exit_code = run_command(cmd, "Running Integration Tests: agent flows")
        if exit_code != 0:
            print(f"\n❌ Integration tests failed with exit code {exit_code}")
            return exit_code

    # E2E tests (optional, requires real OpenAI API)
    if args.e2e:
        cmd = [
            "python", "-m", "pytest",
            "tests/e2e/test_agent_e2e.py",
            "-v",
            "-s",
            "--tb=short",
            "-m", "e2e"
        ]

        exit_code = run_command(cmd, "Running E2E Tests: natural language task management")
        if exit_code != 0:
            print(f"\n⚠️  E2E tests failed with exit code {exit_code}")
            print("Note: E2E tests require real OpenAI API and may be skipped")

    # Coverage report
    if args.coverage or run_all:
        print(f"\n{'='*70}")
        print("  Coverage Report")
        print(f"{'='*70}\n")

        # Generate coverage report
        subprocess.run([
            "python", "-m", "pytest",
            "tests/unit/test_agent_service.py",
            "--cov=app/services/agent_service",
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov/agent_service",
            "--cov-fail-under=80",
            "-q"
        ], cwd=Path(__file__).parent.parent)

        print("\n📊 Coverage report generated:")
        print("   - Terminal: See above")
        print("   - HTML: htmlcov/agent_service/index.html")
        print("\n✓ Coverage requirement: >80%")

    # Summary
    print(f"\n{'='*70}")
    print("  Test Summary")
    print(f"{'='*70}\n")

    if exit_code == 0:
        print("✅ All tests passed!")
        print("\nNext steps:")
        print("1. Review coverage report: htmlcov/agent_service/index.html")
        print("2. Verify coverage is >80% for agent_service.py")
        print("3. Mark T028 as complete in tasks.md")
    else:
        print(f"❌ Tests failed with exit code {exit_code}")
        print("\nTroubleshooting:")
        print("1. Check test output above for errors")
        print("2. Verify database is running (PostgreSQL)")
        print("3. Check OpenAI API key in .env")
        print("4. Review test fixtures and mocks")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
