# ATS (Applicant Tracking System) Scoring Module

A comprehensive ATS scoring system that evaluates resumes against job descriptions using advanced keyword matching techniques.

## Features

- **Multi-layer Keyword Matching**: Exact, fuzzy, and semantic matching
- **Skills & Competencies Matching**: LLM-powered skill extraction and semantic matching
- **Intelligent Keyword Extraction**: Uses spaCy, KeyBERT, and pattern matching
- **Comprehensive Scoring**: Evaluates skills, experience, projects, and certifications
- **Detailed Analysis**: Provides breakdowns and recommendations
- **Easy Integration**: Simple API for quick implementation

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

2. Download the spaCy model:
```bash
python -m spacy download en_core_web_sm
```

## Quick Start

```python
from ats import ATSAPI

# Initialize the API
ats_api = ATSAPI()

# Load resume data (from your JSON file)
with open('resume.json', 'r') as f:
    resume_data = json.load(f)

# Define job description
job_description = """
Full Stack Developer

Requirements:
- Python, JavaScript, TypeScript
- React, Angular, FastAPI
- MongoDB, PostgreSQL
- Docker, Git, AWS
"""

# Score the resume
result = ats_api.score_resume(resume_data, job_description)

# Get the ATS score
print(f"ATS Score: {result['ats_score']:.2f}/100")
```

## Project Structure

The ATS system is organized into modular components:

```
ats/
├── core/          # Shared foundational components
├── metrics/       # Individual scoring metrics
├── scorers/       # Main scoring system
└── api/          # High-level interfaces
```

### Core Components

#### 1. Core Module (`core/`)
- **KeywordExtractor**: Extracts keywords from job descriptions and resumes using spaCy, KeyBERT, and pattern matching
- **MatchingEngine**: Performs exact, fuzzy, and semantic matching between keywords

#### 2. Metrics Module (`metrics/`)
- **SkillsMatcher**: Skills & competencies matching with LLM-powered extraction and semantic matching

#### 3. Scorers Module (`scorers/`)
- **ATSScorer**: Main scoring system that orchestrates all metrics with weighted scoring

#### 4. API Module (`api/`)
- **ATSAPI**: High-level interface for easy integration, batch processing, and file I/O

For detailed information about each module, see the README files in each directory.

## Advanced Usage

### Custom Weights
```python
# Customize matching weights
custom_weights = {
    "exact": 0.6,    # Increase exact match importance
    "fuzzy": 0.2,    # Keep fuzzy matching
    "semantic": 0.2  # Reduce semantic matching
}

result = ats_api.score_resume(resume_data, job_description, custom_weights)
```

### Batch Processing
```python
# Score multiple resumes
resumes = [resume1, resume2, resume3]
results = ats_api.batch_score_resumes(resumes, job_description)

# Get summary statistics
summary = ats_api.get_score_summary(results)
print(f"Average score: {summary['average_score']:.2f}")
```

### Detailed Analysis
```python
result = ats_api.score_resume(resume_data, job_description)

# Category breakdown
for category, score in result['category_breakdown']['category_results'].items():
    print(f"{category}: {score['final_score']:.2f}")

# Keyword coverage
for category, coverage in result['keyword_analysis']['keyword_coverage'].items():
    print(f"{category}: {coverage['coverage_percentage']:.1f}%")

# Recommendations
for rec in result['recommendations']:
    print(f"- {rec}")
```

## Algorithm Details

### Three-Layer Matching Approach

1. **Exact Match (50% weight)**
   - Direct intersection of keyword sets
   - Handles exact matches and synonyms

2. **Fuzzy Match (20% weight)**
   - Uses rapidfuzz for similarity scoring
   - Handles spelling variations and typos
   - Threshold: 90% similarity

3. **Semantic Match (30% weight)**
   - Uses sentence transformers for embeddings
   - Matches related concepts (e.g., "cloud platforms" ≈ "AWS")
   - Threshold: 0.75 cosine similarity

### Scoring Categories

#### Keyword Matching Categories
- **Technical Skills (35%)**: Programming languages, frameworks, methodologies
- **Tools & Technologies (25%)**: Software, platforms, infrastructure
- **Soft Skills (15%)**: Communication, leadership, teamwork
- **Certifications (10%)**: Professional certifications and licenses
- **Action Verbs (10%)**: Leadership and action-oriented terms
- **General Keywords (5%)**: Other relevant terms

#### Skills & Competencies Matching
- **Technical Skills (80%)**: Programming languages, frameworks, tools, technologies
- **Soft Skills (20%)**: Communication, leadership, teamwork, problem-solving

### Additional Metrics

- **Skills & Competencies Matching**: LLM-powered skill extraction and semantic matching (20%)
- **Experience Relevance**: How well experience matches job requirements
- **Education Relevance**: Educational background alignment
- **Project Relevance**: Project portfolio fit
- **Certification Relevance**: Professional certification match
- **Resume Completeness**: Overall resume structure and completeness

## Example Output

```json
{
  "ats_score": 78.45,
  "category_breakdown": {
    "overall_score": 78.45,
    "category_results": {
      "technical_skills": {
        "final_score": 85.2,
        "exact": {"score": 80.0},
        "fuzzy": {"score": 85.0},
        "semantic": {"score": 90.0}
      }
    }
  },
  "keyword_analysis": {
    "keyword_coverage": {
      "technical_skills": {
        "coverage_percentage": 85.2,
        "matches": 23,
        "total_job_keywords": 27
      }
    }
  },
  "recommendations": [
    "Add technical skills: Kubernetes, Terraform",
    "Highlight relevant experience and technologies used"
  ]
}
```

## Configuration

### Model Selection
```python
# Use different models
ats_api = ATSAPI(
    spacy_model="en_core_web_lg",  # Larger, more accurate model
    embedding_model="all-mpnet-base-v2"  # Different embedding model
)
```

### Thresholds
You can adjust matching thresholds in the MatchingEngine:
- Fuzzy matching threshold (default: 90)
- Semantic matching threshold (default: 0.75)

## Performance Considerations

- **First Run**: Initial model loading may take time
- **Memory Usage**: Embedding models require significant RAM
- **Processing Speed**: Semantic matching is computationally intensive
- **Batch Processing**: Use for multiple resumes to amortize model loading

## Troubleshooting

### Common Issues

1. **spaCy Model Not Found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **Out of Memory**
   - Use smaller embedding models
   - Process resumes in smaller batches

3. **Slow Performance**
   - Disable semantic matching for faster processing
   - Use GPU acceleration if available

### Error Handling
```python
result = ats_api.score_resume(resume_data, job_description)
if "error" in result:
    print(f"Error: {result['error']}")
else:
    print(f"Score: {result['ats_score']}")
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License. 