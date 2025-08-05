#!/usr/bin/env python3
"""
Example usage of the ATS scoring system.

This script demonstrates how to use the ATS scoring system to evaluate
a resume against a job description.

The system now includes four main metrics:
1. Keyword Matching (35%) - Traditional keyword-based matching
2. Skills Matching (20%) - Semantic skills matching using LLM
3. Work Experience Relevancy (20%) - Semantic analysis of work experience
   - Title similarity between job and experience roles
   - Responsibility similarity using sentence embeddings
   - Technology stack overlap
   - Experience duration and recency bonuses
4. ATS Compatibility (15%) - NEW: Resume structure and content quality analysis
   - Section presence and completeness validation
   - Content quality and formatting checks
   - ATS-friendly structure verification
"""

import json
import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import from ats
sys.path.append(str(Path(__file__).parent.parent))

from ats.api.ats_api import ATSAPI

def load_resume_data(resume_file_path: str) -> dict:
    """Load resume data from JSON file."""
    try:
        with open(resume_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading resume data: {e}")
        return None

def main():
    """Main function demonstrating ATS scoring usage."""
    
    # Example job description for a Full Stack Developer position
    job_description = """
    Senior Software Engineer (Full Stack Development)

We are seeking an experienced Senior Software Engineer to join our dynamic team. You will be responsible for designing, developing, and maintaining scalable web applications and services. This role requires strong technical expertise and leadership skills to mentor junior developers and drive technical excellence.

Responsibilities:

    • Design and develop scalable web applications using modern technologies
    • Lead technical architecture decisions and code reviews
    • Mentor junior developers and promote best practices
    • Collaborate with cross-functional teams including product managers and designers
    • Implement and maintain CI/CD pipelines
    • Optimize application performance and ensure high availability
    • Troubleshoot and resolve complex technical issues
    • Contribute to technical documentation and knowledge sharing

Required Skills and Qualifications:

    • 5+ years of experience in software development
    • Strong proficiency in JavaScript, TypeScript, and Python
    • Experience with React, Node.js, and Django frameworks
    • Knowledge of databases including PostgreSQL and MongoDB
    • Experience with cloud platforms (AWS, Azure, or GCP)
    • Proficiency with Git and version control systems
    • Understanding of microservices architecture
    • Experience with Docker and containerization
    • Strong problem-solving and analytical skills
    • Excellent communication and teamwork abilities

Preferred Qualifications:

    • Experience with Kubernetes and orchestration tools
    • Knowledge of DevOps practices and tools
    • Experience with Agile/Scrum methodologies
    • Background in fintech or e-commerce domains
    """
    
    # Initialize the ATS API
    print("Initializing ATS scoring system...")
    ats_api = ATSAPI()
    
    # Load resume data from the provided JSON file
    resume_file_path = "final_output-20250805-221547.json"
    
    if not os.path.exists(resume_file_path):
        print(f"Resume file not found: {resume_file_path}")
        print("Please ensure the resume JSON file exists in the outputs directory.")
        return
    
    print(f"Loading resume data from: {resume_file_path}")
    resume_data = load_resume_data(resume_file_path)
    
    if not resume_data:
        print("Failed to load resume data. Exiting.")
        return
    
    # Score the resume against the job description
    print("\nScoring resume against job description...")
    print("=" * 50)
    
    result = ats_api.score_resume(resume_data, job_description)
    
    if "error" in result:
        print(f"Error during scoring: {result['error']}")
        return
    
    # Display the results
    print(f"\n🎯 ATS Score: {result['ats_score']:.2f}/100")
    print("=" * 50)
    
    # Category breakdown
    print("\n📊 Category Breakdown:")
    category_results = result['category_breakdown']['category_results']
    for category, score_data in category_results.items():
        category_name = category.replace('_', ' ').title()
        score = score_data['final_score']
        print(f"  {category_name}: {score:.2f}/100")
    
    # Skills matching breakdown
    print("\n🎯 Skills Matching:")
    skills_results = result['skills_matching']
    print(f"  Overall Skills Score: {skills_results['final_score']:.2f}/100")
    print(f"  Technical Skills: {skills_results['technical_skills']['score']:.2f}/100")
    print(f"  Soft Skills: {skills_results['soft_skills']['score']:.2f}/100")
    
    # Work Experience Relevancy breakdown
    print("\n💼 Work Experience Relevancy:")
    work_experience_results = result['work_experience_relevancy']
    print(f"  Overall Experience Score: {work_experience_results['final_score']:.2f}/100")
    
    # Show job context extracted
    job_context = work_experience_results['job_context']
    print(f"  Target Role: {job_context.get('role_title', 'N/A')}")
    print(f"  Seniority Level: {job_context.get('seniority_level', 'N/A')}")
    print(f"  Required Experience: {job_context.get('required_experience_years', 0)} years")
    
    # Show experience analysis summary
    experience_summary = work_experience_results['experience_analysis']['summary']
    print(f"  Total Experience Entries: {experience_summary['total_experience']}")
    print(f"  Relevant Experience Entries: {experience_summary['relevant_experience']}")
    print(f"  Average Relevance: {experience_summary['average_relevance']:.3f}")
    
    # Show individual experience scores
    experience_entries = work_experience_results['experience_analysis']['experience_entries']
    if experience_entries:
        print("\n  Individual Experience Scores:")
        for i, exp in enumerate(experience_entries, 1):
            print(f"    {i}. {exp['title']} at {exp['company']}: {exp['final_score']:.2f}/100")
            if exp['is_recent']:
                print(f"       (Recent experience - bonus applied)")
    
    # ATS Compatibility breakdown
    print("\n📋 ATS Compatibility:")
    ats_compatibility_results = result['ats_compatibility']
    print(f"  Overall Compatibility Score: {ats_compatibility_results['final_score']:.2f}/100")
    print(f"  Compatibility Level: {ats_compatibility_results['compatibility_level']}")
    print(f"  Total Issues: {ats_compatibility_results['total_issues']}")
    print(f"  Critical Issues: {ats_compatibility_results['critical_issues']}")
    print(f"  Major Issues: {ats_compatibility_results['major_issues']}")
    print(f"  Minor Issues: {ats_compatibility_results['minor_issues']}")
    
    # Show deduction breakdown
    deductions = ats_compatibility_results['deductions']
    print(f"\n  Deduction Breakdown:")
    for category, deduction in deductions.items():
        category_name = category.replace('_', ' ').title()
        print(f"    {category_name}: -{deduction} points")
    
    # Additional metrics
    print("\n📈 Additional Metrics:")
    additional_metrics = result['additional_metrics']
    for metric, value in additional_metrics.items():
        metric_name = metric.replace('_', ' ').title()
        print(f"  {metric_name}: {value:.2f}/100")
    
    # Keyword coverage
    print("\n🔍 Keyword Coverage:")
    keyword_coverage = result['keyword_analysis']['keyword_coverage']
    for category, coverage in keyword_coverage.items():
        category_name = category.replace('_', ' ').title()
        coverage_pct = coverage['coverage_percentage']
        matches = coverage['matches']
        total = coverage['total_job_keywords']
        print(f"  {category_name}: {matches}/{total} ({coverage_pct:.1f}%)")
    
    # Recommendations
    print("\n💡 Recommendations:")
    recommendations = result['recommendations']
    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec}")
    else:
        print("  No specific recommendations at this time.")
    
    # Detailed matching results
    print("\n🔬 Detailed Matching Analysis:")
    
    # Skills matching details
    print("\n  Skills Matching Details:")
    skills_results = result['skills_matching']
    tech_matches = skills_results['technical_skills']['results']['matches']
    soft_matches = skills_results['soft_skills']['results']['matches']
    
    if tech_matches:
        print(f"    Technical Skill Matches: {', '.join(tech_matches[:5])}")
    if soft_matches:
        print(f"    Soft Skill Matches: {', '.join(soft_matches[:5])}")
    
    # Work Experience Relevancy details
    print("\n  Work Experience Relevancy Details:")
    work_experience_results = result['work_experience_relevancy']
    experience_entries = work_experience_results['experience_analysis']['experience_entries']
    
    for i, exp in enumerate(experience_entries, 1):
        print(f"\n    Experience {i}: {exp['title']} at {exp['company']}")
        component_scores = exp['component_scores']
        print(f"      Title Similarity: {component_scores['title_similarity']:.3f}")
        print(f"      Responsibility Similarity: {component_scores['responsibility_similarity']:.3f}")
        print(f"      Technology Overlap: {component_scores['technology_overlap']:.3f}")
        print(f"      Duration Bonus: {component_scores['duration_bonus']:.3f}")
        print(f"      Recency Bonus: {component_scores['recency_bonus']:.3f}")
        print(f"      Final Score: {exp['final_score']:.3f}")
    
    # ATS Compatibility details
    print("\n  ATS Compatibility Details:")
    ats_compatibility_results = result['ats_compatibility']
    
    # Show critical issues
    critical_issues = ats_compatibility_results['issue_breakdown']['critical']
    if critical_issues:
        print(f"\n    Critical Issues:")
        for issue in critical_issues[:3]:  # Show top 3
            print(f"      • {issue}")
    
    # Show major issues
    major_issues = ats_compatibility_results['issue_breakdown']['major']
    if major_issues:
        print(f"\n    Major Issues:")
        for issue in major_issues[:3]:  # Show top 3
            print(f"      • {issue}")
    
    # Show ATS compatibility recommendations
    ats_recommendations = ats_compatibility_results['recommendations']
    if ats_recommendations:
        print(f"\n    ATS Recommendations:")
        for rec in ats_recommendations[:3]:  # Show top 3
            print(f"      • {rec}")
    
    # Keyword matching details
    for category, score_data in category_results.items():
        category_name = category.replace('_', ' ').title()
        print(f"\n  {category_name}:")
        
        exact_score = score_data['exact']['score']
        fuzzy_score = score_data['fuzzy']['score']
        semantic_score = score_data['semantic']['score']
        
        print(f"    Exact Match: {exact_score:.2f}%")
        print(f"    Fuzzy Match: {fuzzy_score:.2f}%")
        print(f"    Semantic Match: {semantic_score:.2f}%")
        
        # Show some matches
        exact_matches = score_data['exact']['results']['matches']
        if exact_matches:
            print(f"    Exact Matches: {', '.join(exact_matches[:5])}")
    
    # Save results to file
    output_file = "ats_scoring_results.json"
    print(f"\n💾 Saving detailed results to: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ ATS scoring completed! Results saved to {output_file}")
    
    # Score interpretation
    score = result['ats_score']
    print(f"\n📋 Score Interpretation:")
    if score >= 80:
        print("  🟢 Excellent match! This resume is highly relevant to the job.")
    elif score >= 60:
        print("  🟡 Good match. The resume shows relevant skills and experience.")
    elif score >= 40:
        print("  🟠 Fair match. Some relevant skills but room for improvement.")
    else:
        print("  🔴 Poor match. Significant improvements needed for this position.")
    
    # Show metric weights
    print(f"\n⚖️ Metric Weights:")
    ats_weights = result['ats_weights']
    for metric, weight in ats_weights.items():
        metric_name = metric.replace('_', ' ').title()
        print(f"  {metric_name}: {weight*100:.0f}%")

if __name__ == "__main__":
    main() 