#!/usr/bin/env python3
"""
Test runner script for the OpenAPI Schema Service
"""
import subprocess
import sys
import os

def run_tests():
    """Run the test suite"""
    print("Running OpenAPI Schema Service Tests...")
    print("=" * 50)
    
    # Set test environment
    os.environ["ALLOW_DUPLICATE_CONTENT"] = "false"
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "test_main.py", 
            "-v", 
            "--tb=short"
        ], check=True)
        
        print("\n" + "=" * 50)
        print("✅ All tests passed!")
        return True
        
    except subprocess.CalledProcessError as e:
        print("\n" + "=" * 50)
        print("❌ Tests failed!")
        return False
    except FileNotFoundError:
        print("❌ pytest not found. Please install requirements: pip install -r requirements.txt")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)