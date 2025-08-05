#!/usr/bin/env python3
"""
Test script for the new ATS Compatibility metric.
"""

import json
import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import from ats
sys.path.append(str(Path(__file__).parent.parent))

from ats.metrics.ats_compatibility_matcher import ATSCompatibilityMatcher

def test_ats_compatibility():
    """Test the ATS compatibility metric."""
    
    # Test case 1: Good resume structure
    good_resume = {
        "name": "John Doe",
        "contact": {
            "email": "john.doe@email.com",
            "phone": "+1-555-0123",
            "address": "123 Main St, City, State"
        },
        "summary": "Experienced software engineer with expertise in full-stack development",
        "skills": {
            "technical_skills": ["Python", "JavaScript", "React", "Node.js", "Django"],
            "soft_skills": ["Leadership", "Communication", "Problem Solving"]
        },
        "experience": [
            {
                "title": "Software Engineer",
                "company": "TechCorp",
                "duration": "2021 - Present",
                "description": "Developed and maintained web applications using modern technologies. Led a team of 5 developers and implemented best practices for code quality and deployment.",
                "responsibilities": [
                    "Built responsive web applications using React and Node.js",
                    "Implemented RESTful APIs using Python and Django",
                    "Worked with PostgreSQL and MongoDB databases"
                ],
                "technologies": ["React", "Node.js", "Python", "Django", "PostgreSQL"]
            }
        ],
        "education": [
            {
                "degree": "Bachelor of Science",
                "field": "Computer Science",
                "institution": "University of Technology",
                "year": "2019"
            }
        ]
    }
    
    # Test case 2: Resume with issues
    problematic_resume = {
        "name": "Jane Smith",
        "contact": {
            "email": "jane.smith@email.com"
            # Missing phone number
        },
        "summary": "Software developer with experience in various technologies 😊",
        "skills": ["Python", "Java"],  # Only 2 skills
        "experience": [
            {
                "title": "Developer",
                "company": "StartupXYZ",
                "duration": "2020 - 2021",
                "description": "Worked on stuff and helped with things. Responsible for duties and participated in activities."  # Generic description
            }
        ]
        # Missing education section
    }
    
    # Initialize the ATS compatibility matcher
    print("🚀 Initializing ATS Compatibility Matcher...")
    ats_matcher = ATSCompatibilityMatcher()
    
    # Test good resume
    print("\n📋 Testing Good Resume Structure...")
    print("=" * 50)
    
    good_results = ats_matcher.calculate_ats_compatibility_score(good_resume)
    
    print(f"Final Score: {good_results['final_score']:.2f}/100")
    print(f"Compatibility Level: {good_results['compatibility_level']}")
    print(f"Total Issues: {good_results['total_issues']}")
    print(f"Critical Issues: {good_results['critical_issues']}")
    print(f"Major Issues: {good_results['major_issues']}")
    print(f"Minor Issues: {good_results['minor_issues']}")
    
    if good_results['all_issues']:
        print(f"\nIssues Found:")
        for issue in good_results['all_issues']:
            print(f"  • {issue}")
    
    if good_results['recommendations']:
        print(f"\nRecommendations:")
        for rec in good_results['recommendations']:
            print(f"  • {rec}")
    
    # Test problematic resume
    print("\n\n📋 Testing Problematic Resume Structure...")
    print("=" * 50)
    
    problematic_results = ats_matcher.calculate_ats_compatibility_score(problematic_resume)
    
    print(f"Final Score: {problematic_results['final_score']:.2f}/100")
    print(f"Compatibility Level: {problematic_results['compatibility_level']}")
    print(f"Total Issues: {problematic_results['total_issues']}")
    print(f"Critical Issues: {problematic_results['critical_issues']}")
    print(f"Major Issues: {problematic_results['major_issues']}")
    print(f"Minor Issues: {problematic_results['minor_issues']}")
    
    if problematic_results['all_issues']:
        print(f"\nIssues Found:")
        for issue in problematic_results['all_issues']:
            print(f"  • {issue}")
    
    if problematic_results['recommendations']:
        print(f"\nRecommendations:")
        for rec in problematic_results['recommendations']:
            print(f"  • {rec}")
    
    # Show deduction breakdown
    print(f"\nDeduction Breakdown:")
    deductions = problematic_results['deductions']
    for category, deduction in deductions.items():
        category_name = category.replace('_', ' ').title()
        print(f"  {category_name}: -{deduction} points")
    
    print(f"\n✅ ATS Compatibility testing completed!")
    
    return good_results, problematic_results

if __name__ == "__main__":
    test_ats_compatibility() 