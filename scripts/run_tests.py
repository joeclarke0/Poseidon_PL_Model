#!/usr/bin/env python3
"""
Test Runner for Premier League Prediction Model
Runs all tests and generates coverage reports
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def run_tests(test_type: str = "all", coverage: bool = True, verbose: bool = False):
    """Run tests with specified options"""
    
    # Get project root
    project_root = Path(__file__).parent.parent
    tests_dir = project_root / "tests"
    
    # Check if tests directory exists
    if not tests_dir.exists():
        print("❌ Tests directory not found")
        return False
    
    # Build pytest command
    cmd = ["python", "-m", "pytest"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend(["--cov=src", "--cov-report=html", "--cov-report=term"])
    
    # Add test directory
    cmd.append(str(tests_dir))
    
    # Run specific test types
    if test_type == "unit":
        cmd.append("-k", "not integration")
    elif test_type == "integration":
        cmd.append("-k", "integration")
    
    print(f"🧪 Running {test_type} tests...")
    print(f"📋 Command: {' '.join(cmd)}")
    
    try:
        # Run tests
        result = subprocess.run(cmd, cwd=project_root, capture_output=True, text=True)
        
        # Print output
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print("⚠️  Warnings/Errors:")
            print(result.stderr)
        
        # Check exit code
        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print(f"❌ Tests failed with exit code {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ Error running tests: {str(e)}")
        return False

def run_config_validation():
    """Run configuration validation"""
    print("🔧 Running configuration validation...")
    
    try:
        # Import and run config validator
        sys.path.append("src")
        from utils.config_validator import ConfigValidator
        
        validator = ConfigValidator()
        is_valid = validator.validate_all_configs()
        
        report = validator.get_validation_report()
        
        if report['valid']:
            print("✅ Configuration validation passed")
        else:
            print("❌ Configuration validation failed")
            for error in report['errors']:
                print(f"  - {error}")
        
        return report['valid']
        
    except Exception as e:
        print(f"❌ Error in configuration validation: {str(e)}")
        return False

def run_linting():
    """Run code linting"""
    print("🔍 Running code linting...")
    
    try:
        # Check if flake8 is available
        result = subprocess.run(["flake8", "--version"], capture_output=True)
        if result.returncode != 0:
            print("⚠️  flake8 not available, skipping linting")
            return True
        
        # Run flake8 on src directory
        cmd = ["flake8", "src", "--max-line-length=100", "--ignore=E501,W503"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.stdout:
            print("❌ Linting issues found:")
            print(result.stdout)
            return False
        else:
            print("✅ Code linting passed")
            return True
            
    except Exception as e:
        print(f"❌ Error in linting: {str(e)}")
        return False

def main():
    """Main test runner function"""
    parser = argparse.ArgumentParser(description="Run tests for Premier League Prediction Model")
    parser.add_argument("--type", choices=["all", "unit", "integration"], default="all",
                       help="Type of tests to run")
    parser.add_argument("--no-coverage", action="store_true", help="Skip coverage report")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--config-only", action="store_true", help="Only run config validation")
    parser.add_argument("--lint-only", action="store_true", help="Only run linting")
    
    args = parser.parse_args()
    
    print("🏆 Premier League Prediction Model - Test Suite")
    print("=" * 50)
    
    success = True
    
    if args.config_only:
        success = run_config_validation()
    elif args.lint_only:
        success = run_linting()
    else:
        # Run all checks
        print("\n1️⃣ Configuration Validation")
        config_valid = run_config_validation()
        
        print("\n2️⃣ Code Linting")
        lint_valid = run_linting()
        
        print("\n3️⃣ Unit Tests")
        tests_valid = run_tests(args.type, not args.no_coverage, args.verbose)
        
        success = config_valid and lint_valid and tests_valid
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All checks passed! Project is ready for production.")
        return 0
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 