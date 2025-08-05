import json
from typing import Dict, List, Optional
from ..core.keyword_extractor import KeywordExtractor
from ..metrics.keyword_matcher import MatchingEngine
from ..metrics.skills_matcher import SkillsMatcher
from ..metrics.work_experience_matcher import WorkExperienceMatcher
from ..metrics.ats_compatibility_matcher import ATSCompatibilityMatcher
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ATSScorer:
    def __init__(self, spacy_model: str = "en_core_web_sm", 
                 embedding_model: str = "all-MiniLM-L6-v2"):
        """
        Initialize the ATS scoring system.
        
        Args:
            spacy_model: spaCy model for NLP processing
            embedding_model: Sentence transformer model for semantic matching
        """
        self.keyword_extractor = KeywordExtractor(spacy_model)
        self.matching_engine = MatchingEngine(embedding_model)
        self.skills_matcher = SkillsMatcher(embedding_model, spacy_model)
        self.work_experience_matcher = WorkExperienceMatcher(embedding_model, spacy_model)
        self.ats_compatibility_matcher = ATSCompatibilityMatcher()
        
        # Default scoring weights for keyword matching
        self.default_weights = {
            "exact": 0.5,
            "fuzzy": 0.2,
            "semantic": 0.3
        }
        
        # Category weights for different skill types
        self.category_weights = {
            "technical_skills": 0.35,
            "tools_technologies": 0.25,
            "soft_skills": 0.15,
            "certifications": 0.10,
            "action_verbs": 0.10,
            "general_keywords": 0.05
        }
        
        # Overall ATS scoring weights (including new ATS compatibility metric)
        self.ats_weights = {
            "keyword_matching": 0.35,      # Reduced from 0.40
            "skills_matching": 0.20,       # Skills matching metric
            "work_experience_relevancy": 0.20,  # Work experience relevancy metric
            "ats_compatibility": 0.15,     # NEW: ATS compatibility metric
            "education_relevance": 0.05,
            "project_relevance": 0.03,
            "certification_relevance": 0.01,
            "resume_completeness": 0.01
        }
    
    def calculate_ats_score(self, resume_data: Dict, job_description: str,
                          custom_weights: Optional[Dict] = None,
                          use_llm_extraction: bool = False) -> Dict:
        """
        Calculate comprehensive ATS score for a resume against a job description.
        
        Args:
            resume_data: Structured resume data (from JSON file)
            job_description: Job description text
            custom_weights: Optional custom weights for matching methods
            use_llm_extraction: Whether to use LLM for keyword extraction
            
        Returns:
            Dictionary with comprehensive ATS scoring results
        """
        try:
            logger.info("Starting ATS score calculation...")
            
            # Step 1: Extract keywords from job description
            logger.info("Extracting keywords from job description...")
            job_keywords = self.keyword_extractor.extract_job_keywords(
                job_description, use_llm=use_llm_extraction
            )
            
            # Step 2: Extract keywords from resume
            logger.info("Extracting keywords from resume...")
            resume_keywords = self.keyword_extractor.extract_resume_keywords(resume_data)
            
            # Step 3: Preprocess keywords
            logger.info("Preprocessing keywords...")
            processed_job_keywords = {}
            processed_resume_keywords = {}
            
            for category in job_keywords.keys():
                processed_job_keywords[category] = self.keyword_extractor.preprocess_keywords(
                    job_keywords[category]
                )
                processed_resume_keywords[category] = self.keyword_extractor.preprocess_keywords(
                    resume_keywords[category]
                )
            
            # Step 4: Perform comprehensive matching by category
            logger.info("Performing keyword matching...")
            matching_weights = custom_weights if custom_weights else self.default_weights
            category_results = self.matching_engine.match_by_category(
                processed_job_keywords, processed_resume_keywords
            )
            
            # Step 5: Calculate skills matching metric
            logger.info("Calculating skills matching...")
            skills_results = self.skills_matcher.calculate_skills_score(job_description, resume_data)
            
            # Step 6: Calculate work experience relevancy metric
            logger.info("Calculating work experience relevancy...")
            work_experience_results = self.work_experience_matcher.calculate_work_experience_score(job_description, resume_data)
            
            # Step 7: Calculate ATS compatibility metric
            logger.info("Calculating ATS compatibility...")
            ats_compatibility_results = self.ats_compatibility_matcher.calculate_ats_compatibility_score(resume_data)
            
            # Step 8: Calculate additional metrics
            logger.info("Calculating additional metrics...")
            additional_metrics = self._calculate_additional_metrics(
                resume_data, job_description, processed_job_keywords, processed_resume_keywords
            )
            
            # Step 9: Compile final results
            final_score = self._calculate_final_score(
                category_results["overall_score"], skills_results["final_score"], 
                work_experience_results["final_score"], ats_compatibility_results["final_score"], additional_metrics
            )
            
            results = {
                "ats_score": final_score,
                "category_breakdown": category_results,
                "skills_matching": skills_results,
                "work_experience_relevancy": work_experience_results,
                "ats_compatibility": ats_compatibility_results,
                "keyword_analysis": {
                    "job_keywords": processed_job_keywords,
                    "resume_keywords": processed_resume_keywords,
                    "keyword_coverage": self._calculate_keyword_coverage(
                        processed_job_keywords, processed_resume_keywords
                    )
                },
                "additional_metrics": additional_metrics,
                "matching_weights": matching_weights,
                "category_weights": self.category_weights,
                "ats_weights": self.ats_weights,
                "recommendations": self._generate_recommendations(
                    category_results, skills_results, work_experience_results, ats_compatibility_results, additional_metrics, processed_job_keywords, processed_resume_keywords
                )
            }
            
            logger.info(f"ATS score calculation completed. Final score: {final_score:.2f}")
            return results
            
        except Exception as e:
            logger.error(f"Error in ATS score calculation: {e}")
            return {
                "error": str(e),
                "ats_score": 0.0
            }
    
    def _calculate_additional_metrics(self, resume_data: Dict, job_description: str,
                                    job_keywords: Dict, resume_keywords: Dict) -> Dict:
        """
        Calculate additional metrics that contribute to ATS score.
        """
        metrics = {}
        
        # Education relevance
        metrics["education_relevance"] = self._calculate_education_relevance(
            resume_data, job_description
        )
        
        # Project relevance
        metrics["project_relevance"] = self._calculate_project_relevance(
            resume_data, job_keywords
        )
        
        # Certification relevance
        metrics["certification_relevance"] = self._calculate_certification_relevance(
            resume_data, job_keywords
        )
        
        # Overall completeness
        metrics["resume_completeness"] = self._calculate_resume_completeness(resume_data)
        
        return metrics
    

    
    def _calculate_education_relevance(self, resume_data: Dict, job_description: str) -> float:
        """
        Calculate education relevance to job requirements.
        """
        if "education" not in resume_data or not resume_data["education"]:
            return 0.0
        
        # Simple keyword matching for education
        education_text = ""
        for edu in resume_data["education"]:
            if "degree" in edu:
                education_text += edu["degree"] + " "
            if "field" in edu:
                education_text += edu["field"] + " "
            if "institution" in edu:
                education_text += edu["institution"] + " "
        
        # Check if education keywords appear in job description
        edu_keywords = self.keyword_extractor.preprocess_keywords([education_text])
        job_doc = self.keyword_extractor.nlp(job_description.lower())
        job_text = " ".join([token.text for token in job_doc if not token.is_stop])
        
        matches = 0
        for keyword in edu_keywords:
            if keyword in job_text:
                matches += 1
        
        return (matches / len(edu_keywords)) * 100 if edu_keywords else 0.0
    
    def _calculate_project_relevance(self, resume_data: Dict, job_keywords: Dict) -> float:
        """
        Calculate project relevance to job requirements.
        """
        if "projects" not in resume_data or not resume_data["projects"]:
            return 0.0
        
        total_relevance = 0.0
        project_count = len(resume_data["projects"])
        
        for project in resume_data["projects"]:
            project_text = ""
            
            if "name" in project:
                project_text += project["name"] + " "
            if "description" in project:
                project_text += project["description"] + " "
            if "technologies" in project:
                project_text += " ".join(project["technologies"]) + " "
            
            # Calculate keyword match
            project_keywords = self.keyword_extractor.preprocess_keywords([project_text])
            
            matches = 0
            total_keywords = 0
            
            for category, keywords in job_keywords.items():
                if keywords:
                    category_matches = len(set(project_keywords) & set(keywords))
                    matches += category_matches
                    total_keywords += len(keywords)
            
            if total_keywords > 0:
                relevance = matches / total_keywords
                total_relevance += relevance
        
        return (total_relevance / project_count) * 100 if project_count > 0 else 0.0
    
    def _calculate_certification_relevance(self, resume_data: Dict, job_keywords: Dict) -> float:
        """
        Calculate certification relevance to job requirements.
        """
        if "certifications" not in resume_data or not resume_data["certifications"]:
            return 0.0
        
        cert_text = ""
        for cert in resume_data["certifications"]:
            if "name" in cert:
                cert_text += cert["name"] + " "
            if "issuer" in cert:
                cert_text += cert["issuer"] + " "
        
        cert_keywords = self.keyword_extractor.preprocess_keywords([cert_text])
        
        # Check against job keywords
        matches = 0
        total_keywords = 0
        
        for category, keywords in job_keywords.items():
            if keywords:
                category_matches = len(set(cert_keywords) & set(keywords))
                matches += category_matches
                total_keywords += len(keywords)
        
        return (matches / total_keywords) * 100 if total_keywords > 0 else 0.0
    
    def _calculate_resume_completeness(self, resume_data: Dict) -> float:
        """
        Calculate how complete the resume is.
        """
        required_sections = ["name", "contact", "summary", "skills", "education", "experience"]
        optional_sections = ["projects", "certifications", "awards", "interests"]
        
        completeness_score = 0.0
        
        # Check required sections
        for section in required_sections:
            if section in resume_data and resume_data[section]:
                completeness_score += 1.0
        
        # Check optional sections
        for section in optional_sections:
            if section in resume_data and resume_data[section]:
                completeness_score += 0.5
        
        # Normalize to percentage
        max_score = len(required_sections) + len(optional_sections) * 0.5
        return (completeness_score / max_score) * 100
    
    def _calculate_keyword_coverage(self, job_keywords: Dict, resume_keywords: Dict) -> Dict:
        """
        Calculate keyword coverage statistics.
        """
        coverage = {}
        
        for category in job_keywords.keys():
            job_kw = set(job_keywords[category])
            resume_kw = set(resume_keywords[category])
            
            if job_kw:
                matches = len(job_kw & resume_kw)
                coverage[category] = {
                    "total_job_keywords": len(job_kw),
                    "total_resume_keywords": len(resume_kw),
                    "matches": matches,
                    "coverage_percentage": (matches / len(job_kw)) * 100
                }
        
        return coverage
    
    def _calculate_final_score(self, category_score: float, skills_score: float, work_experience_score: float, ats_compatibility_score: float, additional_metrics: Dict) -> float:
        """
        Calculate final ATS score combining all metrics including skills matching, work experience relevancy, and ATS compatibility.
        """
        final_score = (
            self.ats_weights["keyword_matching"] * category_score +
            self.ats_weights["skills_matching"] * skills_score +
            self.ats_weights["work_experience_relevancy"] * work_experience_score +
            self.ats_weights["ats_compatibility"] * ats_compatibility_score +
            self.ats_weights["education_relevance"] * additional_metrics["education_relevance"] +
            self.ats_weights["project_relevance"] * additional_metrics["project_relevance"] +
            self.ats_weights["certification_relevance"] * additional_metrics["certification_relevance"] +
            self.ats_weights["resume_completeness"] * additional_metrics["resume_completeness"]
        )
        
        return min(final_score, 100.0)  # Cap at 100
    
    def _generate_recommendations(self, category_results: Dict, skills_results: Dict, work_experience_results: Dict, ats_compatibility_results: Dict, additional_metrics: Dict,
                                job_keywords: Dict, resume_keywords: Dict) -> List[str]:
        """
        Generate recommendations for improving the resume.
        """
        recommendations = []
        
        # Check skills matching
        if skills_results["final_score"] < 60:
            tech_score = skills_results["technical_skills"]["score"]
            soft_score = skills_results["soft_skills"]["score"]
            
            if tech_score < 50:
                missing_tech = set(skills_results["technical_skills"]["job_skills"]) - set(skills_results["technical_skills"]["resume_skills"])
                if missing_tech:
                    recommendations.append(
                        f"Add technical skills: {', '.join(list(missing_tech)[:3])}"
                    )
            
            if soft_score < 30:
                missing_soft = set(skills_results["soft_skills"]["job_skills"]) - set(skills_results["soft_skills"]["resume_skills"])
                if missing_soft:
                    recommendations.append(
                        f"Highlight soft skills: {', '.join(list(missing_soft)[:3])}"
                    )
        
        # Check keyword coverage
        for category, coverage in category_results["category_results"].items():
            if coverage["final_score"] < 50:
                missing_keywords = set(job_keywords[category]) - set(resume_keywords[category])
                if missing_keywords:
                    recommendations.append(
                        f"Add {category.replace('_', ' ')}: {', '.join(list(missing_keywords)[:5])}"
                    )
        
        # Check work experience relevancy
        if work_experience_results["final_score"] < 50:
            recommendations.append("Highlight relevant work experience and responsibilities")
            if work_experience_results.get("experience_analysis", {}).get("summary", {}).get("relevant_experience", 0) == 0:
                recommendations.append("Add more relevant work experience or highlight transferable skills")
        
        # Check ATS compatibility
        if ats_compatibility_results["final_score"] < 70:
            compatibility_issues = ats_compatibility_results.get("all_issues", [])
            if any("Missing section" in issue for issue in compatibility_issues):
                recommendations.append("Add missing required resume sections")
            if any("emojis" in issue for issue in compatibility_issues):
                recommendations.append("Remove emojis and special characters for better ATS parsing")
            if any("generic" in issue for issue in compatibility_issues):
                recommendations.append("Use specific, action-oriented descriptions")
        
        # Check project relevance
        if additional_metrics["project_relevance"] < 50:
            recommendations.append("Add more relevant projects or highlight technologies used")
        
        # Check certifications
        if additional_metrics["certification_relevance"] < 30:
            recommendations.append("Consider adding relevant certifications")
        
        # Check completeness
        if additional_metrics["resume_completeness"] < 80:
            recommendations.append("Complete missing resume sections")
        
        return recommendations[:5]  # Limit to top 5 recommendations 