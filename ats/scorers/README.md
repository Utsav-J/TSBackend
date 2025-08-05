# Scorers Module

This module contains the main ATS scoring system that combines all metrics.

## Components

### ATSScorer
- **Purpose**: Main scoring system that orchestrates all metrics
- **Features**:
  - Combines multiple metrics with weighted scoring
  - Calculates final ATS score (0-100)
  - Generates comprehensive recommendations
  - Provides detailed breakdowns and analysis

## Architecture

The ATSScorer integrates:
1. **Core Components**: KeywordExtractor, MatchingEngine
2. **Metrics**: SkillsMatcher, (future metrics)
3. **Additional Metrics**: Experience, Education, Project relevance, etc.

## Scoring Weights

Current weight distribution:
- **Keyword Matching**: 45%
- **Skills Matching**: 20%
- **Experience Relevance**: 15%
- **Education Relevance**: 5%
- **Project Relevance**: 10%
- **Certification Relevance**: 3%
- **Resume Completeness**: 2%

## Usage

```python
from ats.scorers import ATSScorer

# Initialize scorer
scorer = ATSScorer()

# Calculate comprehensive ATS score
results = scorer.calculate_ats_score(resume_data, job_description)

# Access results
print(f"ATS Score: {results['ats_score']:.2f}/100")
print(f"Skills Score: {results['skills_matching']['final_score']:.2f}/100")
print(f"Recommendations: {results['recommendations']}")
```

## Extending the Scorer

To add new metrics:
1. Create the metric in the `metrics/` module
2. Add the metric to the scorer's initialization
3. Update the scoring weights
4. Integrate the metric into the final score calculation 