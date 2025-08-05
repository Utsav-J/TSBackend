# API Module

This module provides high-level interfaces for easy integration of the ATS scoring system.

## Components

### ATSAPI
- **Purpose**: High-level API for ATS scoring operations
- **Features**:
  - Simple interface for scoring resumes
  - Batch processing capabilities
  - File I/O operations
  - Result export functionality
  - Error handling and logging

## Usage

### Basic Usage
```python
from ats.api import ATSAPI

# Initialize API
ats_api = ATSAPI()

# Score a resume
result = ats_api.score_resume(resume_data, job_description)
print(f"ATS Score: {result['ats_score']:.2f}/100")
```

### File-based Usage
```python
# Score from JSON file
result = ats_api.score_resume_from_file(
    "resume.json", 
    job_description
)
```

### Batch Processing
```python
# Score multiple resumes
resumes = [resume1, resume2, resume3]
results = ats_api.batch_score_resumes(resumes, job_description)

# Get summary
summary = ats_api.get_score_summary(results)
print(f"Average score: {summary['average_score']:.2f}")
```

### Export Results
```python
# Export to JSON file
ats_api.export_results(results, "ats_results.json")
```

## Error Handling

The API includes comprehensive error handling:
- File not found errors
- Invalid JSON errors
- Model loading errors
- Network/API errors

All errors are logged and returned in a structured format. 