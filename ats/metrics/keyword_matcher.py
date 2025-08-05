from typing import List, Dict, Tuple, Set
import numpy as np
from rapidfuzz import fuzz
from sentence_transformers import SentenceTransformer, util
import torch
from collections import defaultdict

class MatchingEngine:
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2"):
        """
        Initialize the matching engine with embedding model for semantic matching.
        
        Args:
            embedding_model: Sentence transformer model name
        """
        try:
            self.embedding_model = SentenceTransformer(embedding_model)
        except Exception as e:
            print(f"Failed to load embedding model {embedding_model}: {e}")
            print("Falling back to exact and fuzzy matching only")
            self.embedding_model = None
    
    def exact_match(self, job_keywords: List[str], resume_keywords: List[str]) -> Tuple[float, Dict]:
        """
        Perform exact matching between job and resume keywords.
        
        Args:
            job_keywords: List of job keywords
            resume_keywords: List of resume keywords
            
        Returns:
            Tuple of (match_percentage, detailed_results)
        """
        job_set = set(job_keywords)
        resume_set = set(resume_keywords)
        
        # Find exact matches
        exact_matches = job_set.intersection(resume_set)
        
        # Calculate match percentage
        if len(job_set) == 0:
            exact_score = 0.0
        else:
            exact_score = len(exact_matches) / len(job_set) * 100
        
        results = {
            "score": exact_score,
            "matches": list(exact_matches),
            "job_keywords": list(job_set),
            "resume_keywords": list(resume_set),
            "match_count": len(exact_matches),
            "total_job_keywords": len(job_set)
        }
        
        return exact_score, results
    
    def fuzzy_match(self, job_keywords: List[str], resume_keywords: List[str], 
                   threshold: int = 90) -> Tuple[float, Dict]:
        """
        Perform fuzzy matching between job and resume keywords.
        
        Args:
            job_keywords: List of job keywords
            resume_keywords: List of resume keywords
            threshold: Similarity threshold (0-100)
            
        Returns:
            Tuple of (match_percentage, detailed_results)
        """
        if not job_keywords:
            return 0.0, {"score": 0.0, "matches": [], "details": []}
        
        matches = []
        match_details = []
        
        for job_kw in job_keywords:
            best_match = None
            best_score = 0
            
            for resume_kw in resume_keywords:
                # Use partial ratio for substring matching
                score = fuzz.partial_ratio(job_kw.lower(), resume_kw.lower())
                
                if score >= threshold and score > best_score:
                    best_score = score
                    best_match = resume_kw
            
            if best_match:
                matches.append(job_kw)
                match_details.append({
                    "job_keyword": job_kw,
                    "resume_keyword": best_match,
                    "similarity_score": best_score
                })
        
        fuzzy_score = len(matches) / len(job_keywords) * 100
        
        results = {
            "score": fuzzy_score,
            "matches": matches,
            "details": match_details,
            "match_count": len(matches),
            "total_job_keywords": len(job_keywords)
        }
        
        return fuzzy_score, results
    
    def semantic_match(self, job_keywords: List[str], resume_keywords: List[str], 
                      threshold: float = 0.75) -> Tuple[float, Dict]:
        """
        Perform semantic matching using sentence embeddings.
        
        Args:
            job_keywords: List of job keywords
            resume_keywords: List of resume keywords
            threshold: Similarity threshold (0-1)
            
        Returns:
            Tuple of (match_percentage, detailed_results)
        """
        if not self.embedding_model or not job_keywords or not resume_keywords:
            return 0.0, {"score": 0.0, "matches": [], "details": []}
        
        try:
            # Encode keywords to embeddings
            job_embeddings = self.embedding_model.encode(job_keywords, convert_to_tensor=True)
            resume_embeddings = self.embedding_model.encode(resume_keywords, convert_to_tensor=True)
            
            # Calculate cosine similarity
            similarity_scores = util.pytorch_cos_sim(job_embeddings, resume_embeddings)
            
            # Find best matches for each job keyword
            matches = []
            match_details = []
            
            for i, job_kw in enumerate(job_keywords):
                # Get similarity scores for this job keyword
                job_similarities = similarity_scores[i]
                
                # Find best matching resume keyword
                best_idx = torch.argmax(job_similarities).item()
                best_score = job_similarities[best_idx].item()
                
                if best_score >= threshold:
                    matches.append(job_kw)
                    match_details.append({
                        "job_keyword": job_kw,
                        "resume_keyword": resume_keywords[best_idx],
                        "similarity_score": best_score
                    })
            
            semantic_score = len(matches) / len(job_keywords) * 100
            
            results = {
                "score": semantic_score,
                "matches": matches,
                "details": match_details,
                "match_count": len(matches),
                "total_job_keywords": len(job_keywords)
            }
            
            return semantic_score, results
            
        except Exception as e:
            print(f"Semantic matching failed: {e}")
            return 0.0, {"score": 0.0, "matches": [], "details": [], "error": str(e)}
    
    def comprehensive_match(self, job_keywords: List[str], resume_keywords: List[str],
                          weights: Dict[str, float] = None) -> Dict:
        """
        Perform comprehensive matching using all three methods.
        
        Args:
            job_keywords: List of job keywords
            resume_keywords: List of resume keywords
            weights: Dictionary with weights for each matching method
                   Default: {"exact": 0.5, "fuzzy": 0.2, "semantic": 0.3}
            
        Returns:
            Dictionary with comprehensive matching results
        """
        if weights is None:
            weights = {"exact": 0.5, "fuzzy": 0.2, "semantic": 0.3}
        
        # Perform all three types of matching
        exact_score, exact_results = self.exact_match(job_keywords, resume_keywords)
        fuzzy_score, fuzzy_results = self.fuzzy_match(job_keywords, resume_keywords)
        semantic_score, semantic_results = self.semantic_match(job_keywords, resume_keywords)
        
        # Calculate weighted final score
        final_score = (
            weights["exact"] * exact_score +
            weights["fuzzy"] * fuzzy_score +
            weights["semantic"] * semantic_score
        )
        
        # Compile comprehensive results
        results = {
            "final_score": final_score,
            "weights": weights,
            "exact": {
                "score": exact_score,
                "results": exact_results
            },
            "fuzzy": {
                "score": fuzzy_score,
                "results": fuzzy_results
            },
            "semantic": {
                "score": semantic_score,
                "results": semantic_results
            },
            "summary": {
                "total_job_keywords": len(set(job_keywords)),
                "total_resume_keywords": len(set(resume_keywords)),
                "exact_matches": len(exact_results["matches"]),
                "fuzzy_matches": len(fuzzy_results["matches"]),
                "semantic_matches": len(semantic_results["matches"])
            }
        }
        
        return results
    
    def match_by_category(self, job_keywords: Dict[str, List[str]], 
                         resume_keywords: Dict[str, List[str]]) -> Dict:
        """
        Match keywords by category (technical_skills, tools_technologies, etc.).
        
        Args:
            job_keywords: Dictionary of job keywords by category
            resume_keywords: Dictionary of resume keywords by category
            
        Returns:
            Dictionary with matching results by category
        """
        category_results = {}
        total_score = 0
        total_weight = 0
        
        # Define category weights (you can adjust these)
        category_weights = {
            "technical_skills": 0.35,
            "tools_technologies": 0.25,
            "soft_skills": 0.15,
            "certifications": 0.10,
            "action_verbs": 0.10,
            "general_keywords": 0.05
        }
        
        for category in job_keywords.keys():
            if category in resume_keywords and category in category_weights:
                job_kw = job_keywords[category]
                resume_kw = resume_keywords[category]
                
                if job_kw:  # Only process if job has keywords in this category
                    match_result = self.comprehensive_match(job_kw, resume_kw)
                    category_results[category] = match_result
                    
                    # Add to weighted total
                    weight = category_weights[category]
                    total_score += match_result["final_score"] * weight
                    total_weight += weight
        
        # Calculate overall weighted score
        overall_score = total_score / total_weight if total_weight > 0 else 0
        
        return {
            "overall_score": overall_score,
            "category_results": category_results,
            "category_weights": category_weights
        } 