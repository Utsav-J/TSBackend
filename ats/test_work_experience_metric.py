#!/usr/bin/env python3
"""
Test script for the new Work Experience Relevancy metric.
"""

import json
import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import from ats
sys.path.append(str(Path(__file__).parent.parent))

from ats.metrics.work_experience_matcher import WorkExperienceMatcher

def test_work_experience_metric():
    """Test the work experience relevancy metric."""
    
    # Sample job description
    job_description = """
    Senior Software Engineer (Full Stack)

    We are looking for a Senior Software Engineer to join our team. You will be responsible for:
    
    • Designing and developing scalable web applications
    • Working with modern technologies like React, Node.js, and Python
    • Collaborating with cross-functional teams
    • Mentoring junior developers
    • Implementing best practices and code reviews
    
    Required Skills:
    • 5+ years of experience in software development
    • Strong knowledge of JavaScript, TypeScript, and Python
    • Experience with React, Node.js, and Django
    • Knowledge of databases like PostgreSQL and MongoDB
    • Experience with cloud platforms (AWS, Azure)
    • Git and version control
    """
    
    # Sample resume data
    resume_data = {
        "experience": [
            {
                "title": "Software Engineer",
                "company": "TechCorp",
                "industry": "Technology",
                "duration": "2021 - Present",
                "description": "Developed and maintained web applications",
                "responsibilities": [
                    "Built responsive web applications using React and Node.js",
                    "Implemented RESTful APIs using Python and Django",
                    "Worked with PostgreSQL and MongoDB databases",
                    "Deployed applications to AWS cloud platform",
                    "Collaborated with cross-functional teams"
                ],
                "technologies": ["React", "Node.js", "Python", "Django", "PostgreSQL", "MongoDB", "AWS", "Git"]
            },
            {
                "title": "Junior Developer",
                "company": "StartupXYZ",
                "industry": "Fintech",
                "duration": "2019 - 2021",
                "description": "Assisted in development of financial applications",
                "responsibilities": [
                    "Assisted in frontend development using JavaScript",
                    "Worked with SQL databases",
                    "Participated in code reviews",
                    "Learned modern development practices"
                ],
                "technologies": ["JavaScript", "SQL", "Git"]
            }
        ]
    }
    
    # Initialize the work experience matcher
    print("Initializing Work Experience Matcher...")
    work_experience_matcher = WorkExperienceMatcher()
    
    # Calculate work experience relevancy score
    print("\nCalculating work experience relevancy score...")
    print("=" * 50)
    
    results = work_experience_matcher.calculate_work_experience_score(job_description, resume_data)
    
    # Display results
    print(f"Final Score: {results['final_score']:.2f}%")
    print(f"Job Context: {results['job_context']}")
    print(f"Work History Count: {len(results['work_history'])}")
    
    print("\nExperience Analysis:")
    print("-" * 30)
    for i, exp in enumerate(results['experience_analysis']['experience_entries']):
        print(f"\nExperience {i+1}: {exp['title']} at {exp['company']}")
        print(f"  Duration: {exp['duration']}")
        print(f"  Years Experience: {exp['years_experience']}")
        print(f"  Is Recent: {exp['is_recent']}")
        print(f"  Final Score: {exp['final_score']:.2f}")
        print(f"  Component Scores:")
        for component, score in exp['component_scores'].items():
            print(f"    {component}: {score:.3f}")
    
    print(f"\nSummary:")
    print(f"  Total Experience: {results['experience_analysis']['summary']['total_experience']}")
    print(f"  Relevant Experience: {results['experience_analysis']['summary']['relevant_experience']}")
    print(f"  Average Relevance: {results['experience_analysis']['summary']['average_relevance']:.3f}")
    
    print(f"\nWeights: {results['weights']}")
    print(f"Bonuses: {results['bonuses']}")
    
    return results

if __name__ == "__main__":
    test_work_experience_metric() 