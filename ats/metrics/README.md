# Metrics Module

This module contains individual ATS scoring metrics that can be combined for comprehensive evaluation.

## Current Metrics

### SkillsMatcher
- **Purpose**: Skills & Competencies Matching (15-25% weight)
- **Features**: 
  - LLM-powered skill extraction from job descriptions
  - Semantic skill matching using embeddings
  - Technical vs soft skills separation (80/20 weighting)
  - Fallback pattern matching when LLM unavailable

## Adding New Metrics

To add a new metric:

1. Create a new file in this directory (e.g., `experience_matcher.py`)
2. Implement the metric class with a `calculate_score()` method
3. Update the `__init__.py` file to export the new class
4. Integrate the metric into the main `ATSScorer`

### Example Metric Structure

```python
class ExperienceMatcher:
    def __init__(self, **kwargs):
        # Initialize the metric
        
    def calculate_experience_score(self, job_description: str, resume_data: Dict) -> Dict:
        # Calculate the metric score
        return {
            "final_score": score,
            "details": {...},
            "recommendations": [...]
        }
```

## Usage

```python
from ats.metrics import SkillsMatcher

# Initialize metric
skills_matcher = SkillsMatcher()

# Calculate score
results = skills_matcher.calculate_skills_score(job_description, resume_data)
print(f"Skills Score: {results['final_score']:.2f}/100")
``` 