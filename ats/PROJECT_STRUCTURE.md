# ATS Project Structure

```
ats/
├── __init__.py                 # Main module exports
├── README.md                   # Main documentation
├── requirements.txt            # Dependencies
├── example_usage.py           # Usage examples
├── PROJECT_STRUCTURE.md       # This file
│
├── core/                      # Shared foundational components
│   ├── __init__.py
│   ├── README.md
│   ├── keyword_extractor.py   # Keyword extraction logic
│   └── matching_engine.py     # Matching algorithms
│
├── metrics/                   # Individual scoring metrics
│   ├── __init__.py
│   ├── README.md
│   └── skills_matcher.py      # Skills & competencies matching
│
├── scorers/                   # Main scoring system
│   ├── __init__.py
│   ├── README.md
│   └── ats_scorer.py         # Main ATS scoring orchestrator
│
└── api/                      # High-level interfaces
    ├── __init__.py
    ├── README.md
    └── ats_api.py            # High-level API interface
```

## Module Responsibilities

### Core Module (`core/`)
**Purpose**: Foundational components shared across all metrics
- **KeywordExtractor**: Extracts and preprocesses keywords from job descriptions and resumes
- **MatchingEngine**: Performs exact, fuzzy, and semantic matching between keywords

### Metrics Module (`metrics/`)
**Purpose**: Individual scoring metrics that can be combined
- **SkillsMatcher**: Skills & competencies matching (15-25% weight)
- **Future metrics**: Experience matching, education matching, etc.

### Scorers Module (`scorers/`)
**Purpose**: Main scoring system that orchestrates all metrics
- **ATSScorer**: Combines all metrics with weighted scoring to produce final ATS score

### API Module (`api/`)
**Purpose**: High-level interfaces for easy integration
- **ATSAPI**: Simple interface for scoring resumes, batch processing, file I/O

## Adding New Metrics

To add a new metric (e.g., Experience Matching):

1. **Create the metric** in `metrics/experience_matcher.py`:
   ```python
   class ExperienceMatcher:
       def calculate_experience_score(self, job_description, resume_data):
           # Implementation
           return {"final_score": score, "details": {...}}
   ```

2. **Update metrics/__init__.py**:
   ```python
   from .experience_matcher import ExperienceMatcher
   __all__ = ["SkillsMatcher", "ExperienceMatcher"]
   ```

3. **Integrate into ATSScorer** in `scorers/ats_scorer.py`:
   ```python
   from ..metrics.experience_matcher import ExperienceMatcher
   
   class ATSScorer:
       def __init__(self):
           self.experience_matcher = ExperienceMatcher()
           # Update weights
           self.ats_weights["experience_matching"] = 0.15
   ```

4. **Update main __init__.py**:
   ```python
   from .metrics.experience_matcher import ExperienceMatcher
   __all__ = [..., "ExperienceMatcher"]
   ```

## Import Patterns

### From outside the package:
```python
from ats import ATSAPI, ATSScorer, SkillsMatcher
```

### From within the package:
```python
from .core import KeywordExtractor
from .metrics import SkillsMatcher
from .scorers import ATSScorer
```

## Benefits of This Structure

1. **Modularity**: Each metric is self-contained and can be developed independently
2. **Reusability**: Core components can be shared across multiple metrics
3. **Maintainability**: Clear separation of concerns makes code easier to maintain
4. **Extensibility**: Easy to add new metrics without modifying existing code
5. **Testing**: Each module can be tested independently
6. **Documentation**: Each module has its own README explaining its purpose 