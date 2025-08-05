# Core Module

This module contains the foundational components shared across all ATS metrics.

## Components

### KeywordExtractor
- Extracts keywords from job descriptions and resumes
- Uses spaCy, KeyBERT, and pattern matching
- Provides preprocessing and normalization functions

### MatchingEngine
- Performs exact, fuzzy, and semantic matching
- Handles three-layer matching approach
- Provides comprehensive matching results

## Usage

```python
from ats.core import KeywordExtractor, MatchingEngine

# Initialize components
extractor = KeywordExtractor()
matcher = MatchingEngine()

# Extract keywords
job_keywords = extractor.extract_job_keywords(job_description)
resume_keywords = extractor.extract_resume_keywords(resume_data)

# Perform matching
results = matcher.comprehensive_match(job_keywords, resume_keywords)
``` 