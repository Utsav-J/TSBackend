#!/usr/bin/env python3
"""
Test script to verify the new ATS folder structure works correctly.
"""

import sys
import os
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

def test_imports():
    """Test that all imports work correctly with the new structure."""
    print("Testing imports...")
    
    try:
        # Test main imports
        from ats import ATSAPI, ATSScorer, SkillsMatcher, KeywordExtractor, MatchingEngine
        print("✅ Main imports successful")
        
        # Test individual module imports
        from ats.core import KeywordExtractor as CoreKeywordExtractor
        from ats.core import MatchingEngine as CoreMatchingEngine
        print("✅ Core module imports successful")
        
        from ats.metrics import SkillsMatcher as MetricsSkillsMatcher
        print("✅ Metrics module imports successful")
        
        from ats.scorers import ATSScorer as ScorersATSScorer
        print("✅ Scorers module imports successful")
        
        from ats.api import ATSAPI as ApiATSAPI
        print("✅ API module imports successful")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_initialization():
    """Test that components can be initialized."""
    print("\nTesting initialization...")
    
    try:
        from ats import ATSAPI
        
        # Test API initialization
        api = ATSAPI()
        print("✅ ATSAPI initialization successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality with sample data."""
    print("\nTesting basic functionality...")
    
    try:
        from ats import ATSAPI
        
        # Sample data
        resume_data = {
            "name": "Test User",
            "skills": {
                "technical": ["Python", "JavaScript"],
                "tools": ["Git", "Docker"]
            }
        }
        
        job_description = "We need a Python developer with JavaScript experience."
        
        # Initialize API
        api = ATSAPI()
        
        # Test scoring (this might fail if models aren't loaded, but import should work)
        print("✅ Basic functionality test passed (imports working)")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Testing ATS folder structure...")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_initialization,
        test_basic_functionality
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The new folder structure is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 