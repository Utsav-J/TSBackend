import json
from typing import Dict, Optional
from ..scorers.ats_scorer import ATSScorer
import logging

logger = logging.getLogger(__name__)

class ATSAPI:
    def __init__(self, spacy_model: str = "en_core_web_sm", 
                 embedding_model: str = "all-MiniLM-L6-v2"):
        """
        Initialize the ATS API interface.
        
        Args:
            spacy_model: spaCy model for NLP processing
            embedding_model: Sentence transformer model for semantic matching
        """
        self.scorer = ATSScorer(spacy_model, embedding_model)
    
    def score_resume(self, resume_data: Dict, job_description: str,
                    custom_weights: Optional[Dict] = None,
                    use_llm_extraction: bool = False) -> Dict:
        """
        Score a resume against a job description.
        
        Args:
            resume_data: Structured resume data
            job_description: Job description text
            custom_weights: Optional custom weights for matching methods
            use_llm_extraction: Whether to use LLM for keyword extraction
            
        Returns:
            Dictionary with ATS scoring results
        """
        try:
            return self.scorer.calculate_ats_score(
                resume_data, job_description, custom_weights, use_llm_extraction
            )
        except Exception as e:
            logger.error(f"Error in ATS API: {e}")
            return {"error": str(e), "ats_score": 0.0}
    
    def score_resume_from_file(self, resume_file_path: str, job_description: str,
                             custom_weights: Optional[Dict] = None,
                             use_llm_extraction: bool = False) -> Dict:
        """
        Score a resume from a JSON file against a job description.
        
        Args:
            resume_file_path: Path to resume JSON file
            job_description: Job description text
            custom_weights: Optional custom weights for matching methods
            use_llm_extraction: Whether to use LLM for keyword extraction
            
        Returns:
            Dictionary with ATS scoring results
        """
        try:
            with open(resume_file_path, 'r', encoding='utf-8') as f:
                resume_data = json.load(f)
            
            return self.score_resume(resume_data, job_description, custom_weights, use_llm_extraction)
        except FileNotFoundError:
            return {"error": f"Resume file not found: {resume_file_path}", "ats_score": 0.0}
        except json.JSONDecodeError:
            return {"error": f"Invalid JSON in resume file: {resume_file_path}", "ats_score": 0.0}
        except Exception as e:
            logger.error(f"Error reading resume file: {e}")
            return {"error": str(e), "ats_score": 0.0}
    
    def batch_score_resumes(self, resumes: list, job_description: str,
                          custom_weights: Optional[Dict] = None,
                          use_llm_extraction: bool = False) -> list:
        """
        Score multiple resumes against a job description.
        
        Args:
            resumes: List of resume data dictionaries
            job_description: Job description text
            custom_weights: Optional custom weights for matching methods
            use_llm_extraction: Whether to use LLM for keyword extraction
            
        Returns:
            List of ATS scoring results
        """
        results = []
        
        for i, resume_data in enumerate(resumes):
            try:
                result = self.score_resume(resume_data, job_description, custom_weights, use_llm_extraction)
                result["resume_index"] = i
                results.append(result)
            except Exception as e:
                logger.error(f"Error scoring resume {i}: {e}")
                results.append({
                    "error": str(e),
                    "ats_score": 0.0,
                    "resume_index": i
                })
        
        return results
    
    def get_score_summary(self, results: list) -> Dict:
        """
        Generate a summary of batch scoring results.
        
        Args:
            results: List of ATS scoring results
            
        Returns:
            Dictionary with summary statistics
        """
        if not results:
            return {"error": "No results to summarize"}
        
        scores = [r.get("ats_score", 0) for r in results if "error" not in r]
        
        if not scores:
            return {"error": "No valid scores found"}
        
        summary = {
            "total_resumes": len(results),
            "valid_scores": len(scores),
            "average_score": sum(scores) / len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
            "score_distribution": {
                "excellent": len([s for s in scores if s >= 80]),
                "good": len([s for s in scores if 60 <= s < 80]),
                "fair": len([s for s in scores if 40 <= s < 60]),
                "poor": len([s for s in scores if s < 40])
            }
        }
        
        return summary
    
    def export_results(self, results: list, output_file: str) -> bool:
        """
        Export scoring results to a JSON file.
        
        Args:
            results: List of ATS scoring results
            output_file: Path to output JSON file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error exporting results: {e}")
            return False 