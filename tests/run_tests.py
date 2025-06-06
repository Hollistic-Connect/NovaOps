"""
NovaOps Test Runner
Runs all tests and generates a coverage report
"""

import os
import sys
import pytest
import coverage
import asyncio
from datetime import datetime

def run_tests():
    """Run all tests and generate coverage report"""
    # Start coverage
    cov = coverage.Coverage(
        branch=True,
        source=['core', 'discord_bot'],
        omit=[
            '*/tests/*',
            '*/migrations/*',
            '*/__init__.py'
        ]
    )
    cov.start()
    
    try:
        # Run tests
        print("\n🧪 Running NovaOps tests...\n")
        
        # Add test directory to path
        test_dir = os.path.dirname(os.path.abspath(__file__))
        sys.path.insert(0, os.path.dirname(test_dir))
        
        # Run pytest
        result = pytest.main([
            '-v',  # Verbose output
            '--asyncio-mode=auto',  # Handle async tests
            '--tb=short',  # Shorter tracebacks
            '-p', 'no:warnings',  # Disable warning capture
            test_dir  # Test directory
        ])
        
        # Stop coverage
        cov.stop()
        cov.save()
        
        # Generate reports
        print("\n📊 Generating coverage reports...\n")
        
        # Console report
        cov.report()
        
        # HTML report
        report_dir = os.path.join(test_dir, 'coverage_report')
        cov.html_report(directory=report_dir)
        
        print(f"\n💾 HTML coverage report saved to: {report_dir}")
        
        # Return test result
        return result == 0
        
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        return False
    finally:
        # Clean up coverage
        cov.erase()

def generate_test_summary(success: bool):
    """Generate a test summary"""
    summary = {
        "timestamp": datetime.now().isoformat(),
        "success": success,
        "python_version": sys.version,
        "platform": sys.platform
    }
    
    # Save summary
    test_dir = os.path.dirname(os.path.abspath(__file__))
    summary_file = os.path.join(test_dir, 'test_summary.json')
    
    import json
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n📝 Test summary saved to: {summary_file}")

if __name__ == '__main__':
    # Run tests
    success = run_tests()
    
    # Generate summary
    generate_test_summary(success)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1) 