"""
ATS (Applicant Tracking System) Scoring Module

This module provides comprehensive ATS scoring functionality for evaluating
resumes against job descriptions using advanced keyword matching techniques.

Main Components:
- KeywordExtractor: Extracts keywords from job descriptions and resumes
- MatchingEngine: Performs exact, fuzzy, and semantic matching
- ATSScorer: Main scoring system that combines all components
- ATSAPI: High-level API for easy integration

Example Usage:
    from ats import ATSAPI
    
    # Initialize the API
    ats_api = ATSAPI()
    
    # Score a resume against a job description
    result = ats_api.score_resume(resume_data, job_description)
    print(f"ATS Score: {result['ats_score']:.2f}/100")
"""

from .core.keyword_extractor import KeywordExtractor
from .metrics.keyword_matcher import MatchingEngine
from .metrics.skills_matcher import SkillsMatcher
from .scorers.ats_scorer import ATSScorer
from .api.ats_api import ATSAPI

__version__ = "1.1.0"
__author__ = "TailorSwitch Team"

__all__ = [
    "KeywordExtractor",
    "MatchingEngine",
    "SkillsMatcher",
    "ATSScorer",
    "ATSAPI"
]
