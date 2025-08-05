import json
import re
from typing import Dict, List, Tuple, Optional
from sentence_transformers import SentenceTransformer, util
import torch
import spacy
from google import genai
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class WorkExperienceMatcher:
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2", spacy_model: str = "en_core_web_sm"):
        """Initialize the work experience matcher."""
        try:
            self.embedding_model = SentenceTransformer(embedding_model)
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            self.embedding_model = None
        
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", spacy_model])
            self.nlp = spacy.load(spacy_model)
        
        try:
            self.genai_client = genai.Client()
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.genai_client = None
    
    def extract_job_context_llm(self, job_description: str) -> Dict[str, any]:
        """Extract core role context from job description using LLM."""
        if not self.genai_client:
            return self._extract_job_context_fallback(job_description)
        
        try:
            prompt = f"""
            Extract the following from the job description in JSON format:
            
            Job Description:
            {job_description}
            
            Return the result in this exact JSON format:
            {{
              "role_title": "string",
              "responsibilities": ["string", "string", ...],
              "preferred_industry": "string",
              "expected_technologies": ["string", "string", ...],
              "required_experience_years": number,
              "seniority_level": "string"
            }}
            """
            
            response = self.genai_client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            
            try:
                context_data = json.loads(response.text)
                return {
                    "role_title": context_data.get("role_title", ""),
                    "responsibilities": context_data.get("responsibilities", []),
                    "preferred_industry": context_data.get("preferred_industry", ""),
                    "expected_technologies": context_data.get("expected_technologies", []),
                    "required_experience_years": context_data.get("required_experience_years", 0),
                    "seniority_level": context_data.get("seniority_level", "")
                }
            except json.JSONDecodeError:
                return self._extract_job_context_fallback(job_description)
                
        except Exception as e:
            logger.error(f"LLM context extraction failed: {e}")
            return self._extract_job_context_fallback(job_description)
    
    def _extract_job_context_fallback(self, job_description: str) -> Dict[str, any]:
        """Fallback method for job context extraction."""
        context = {
            "role_title": "",
            "responsibilities": [],
            "preferred_industry": "",
            "expected_technologies": [],
            "required_experience_years": 0,
            "seniority_level": ""
        }
        
        # Extract role title
        title_patterns = [
            r'(?:We are looking for|Seeking|Hiring)\s+(?:a\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:position|role|job)'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, job_description, re.IGNORECASE)
            if match:
                context["role_title"] = match.group(1).strip()
                break
        
        # Extract responsibilities
        responsibility_patterns = [
            r'[•\-\*]\s*([^•\-\*\n]+)',
            r'\d+\.\s*([^•\-\*\n]+)'
        ]
        
        for pattern in responsibility_patterns:
            matches = re.findall(pattern, job_description, re.IGNORECASE)
            context["responsibilities"].extend([m.strip() for m in matches if len(m.strip()) > 10])
        
        # Extract technologies
        tech_keywords = [
            'python', 'java', 'javascript', 'typescript', 'react', 'angular', 'vue',
            'node.js', 'django', 'flask', 'spring', 'sql', 'postgresql', 'mysql',
            'mongodb', 'redis', 'docker', 'kubernetes', 'aws', 'azure', 'gcp'
        ]
        
        job_lower = job_description.lower()
        for tech in tech_keywords:
            if tech in job_lower:
                context["expected_technologies"].append(tech)
        
        # Extract experience years
        exp_match = re.search(r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s+)?experience', job_description, re.IGNORECASE)
        if exp_match:
            context["required_experience_years"] = int(exp_match.group(1))
        
        # Determine seniority level
        if any(word in job_description.lower() for word in ['junior', 'entry', 'graduate']):
            context["seniority_level"] = "junior"
        elif any(word in job_description.lower() for word in ['senior', 'lead', 'principal']):
            context["seniority_level"] = "senior"
        else:
            context["seniority_level"] = "mid"
        
        return context
    
    def extract_work_history(self, resume_data: Dict) -> List[Dict]:
        """Extract structured work history from resume data."""
        work_history = []
        
        if "experience" not in resume_data or not resume_data["experience"]:
            return work_history
        
        for exp in resume_data["experience"]:
            work_entry = {
                "title": exp.get("title", ""),
                "company": exp.get("company", ""),
                "industry": exp.get("industry", ""),
                "duration": exp.get("duration", ""),
                "description": exp.get("description", ""),
                "responsibilities": exp.get("responsibilities", []),
                "technologies": exp.get("technologies", []),
                "years_experience": self._calculate_years_experience(exp.get("duration", "")),
                "is_recent": self._is_recent_experience(exp.get("duration", ""))
            }
            work_history.append(work_entry)
        
        return work_history
    
    def _calculate_years_experience(self, duration: str) -> float:
        """Calculate years of experience from duration string."""
        if not duration:
            return 0.0
        
        year_patterns = [
            r'(\d+(?:\.\d+)?)\s*(?:years?|yrs?)',
            r'(\d+)\s*(?:months?|mos?)'
        ]
        
        total_years = 0.0
        
        for pattern in year_patterns:
            matches = re.findall(pattern, duration.lower())
            for match in matches:
                years = float(match)
                if 'month' in pattern:
                    years /= 12
                total_years += years
        
        return total_years
    
    def _is_recent_experience(self, duration: str) -> bool:
        """Determine if experience is recent (within last 3 years)."""
        if not duration:
            return False
        
        recent_patterns = [
            r'present|current|ongoing',
            r'202[3-4]|202[2-4]',
            r'last\s+\d+\s+(?:years?|yrs?)'
        ]
        
        for pattern in recent_patterns:
            if re.search(pattern, duration.lower()):
                return True
        
        return False
    
    def calculate_title_similarity(self, job_title: str, experience_title: str) -> float:
        """Calculate similarity between job title and experience title."""
        if not job_title or not experience_title or not self.embedding_model:
            return 0.0
        
        try:
            job_embedding = self.embedding_model.encode([job_title.lower()])
            exp_embedding = self.embedding_model.encode([experience_title.lower()])
            similarity = util.pytorch_cos_sim(job_embedding, exp_embedding)[0][0].item()
            return max(0.0, similarity)
        except Exception as e:
            logger.error(f"Title similarity calculation failed: {e}")
            return 0.0
    
    def calculate_responsibility_similarity(self, job_responsibilities: List[str], 
                                         experience_responsibilities: List[str]) -> float:
        """Calculate semantic similarity between job and experience responsibilities."""
        if not job_responsibilities or not experience_responsibilities or not self.embedding_model:
            return 0.0
        
        try:
            job_text = " ".join(job_responsibilities)
            exp_text = " ".join(experience_responsibilities)
            
            job_embedding = self.embedding_model.encode([job_text])
            exp_embedding = self.embedding_model.encode([exp_text])
            
            similarity = util.pytorch_cos_sim(job_embedding, exp_embedding)[0][0].item()
            return max(0.0, similarity)
        except Exception as e:
            logger.error(f"Responsibility similarity calculation failed: {e}")
            return 0.0
    
    def calculate_technology_overlap(self, job_technologies: List[str], 
                                   experience_technologies: List[str]) -> float:
        """Calculate technology stack overlap between job and experience."""
        if not job_technologies or not experience_technologies:
            return 0.0
        
        job_tech_set = set(self._normalize_tech_name(tech) for tech in job_technologies)
        exp_tech_set = set(self._normalize_tech_name(tech) for tech in experience_technologies)
        
        intersection = len(job_tech_set.intersection(exp_tech_set))
        union = len(job_tech_set.union(exp_tech_set))
        
        return intersection / union if union > 0 else 0.0
    
    def _normalize_tech_name(self, tech: str) -> str:
        """Normalize technology names for better matching."""
        tech_lower = tech.lower().strip()
        
        tech_mappings = {
            'js': 'javascript',
            'ts': 'typescript',
            'react.js': 'react',
            'reactjs': 'react',
            'nodejs': 'node.js',
            'postgres': 'postgresql',
            'aws': 'amazon web services'
        }
        
        return tech_mappings.get(tech_lower, tech_lower)
    
    def calculate_experience_score(self, work_history: List[Dict], job_context: Dict) -> Dict:
        """Calculate comprehensive work experience relevancy score."""
        if not work_history:
            return {
                "final_score": 0.0,
                "experience_entries": [],
                "summary": {
                    "total_experience": 0,
                    "relevant_experience": 0,
                    "average_relevance": 0.0
                }
            }
        
        experience_scores = []
        total_relevance = 0.0
        
        for exp in work_history:
            # Calculate component scores
            title_score = self.calculate_title_similarity(
                job_context["role_title"], exp["title"]
            )
            
            responsibility_score = self.calculate_responsibility_similarity(
                job_context["responsibilities"], exp["responsibilities"]
            )
            
            tech_score = self.calculate_technology_overlap(
                job_context["expected_technologies"], exp["technologies"]
            )
            
            # Calculate bonuses
            duration_bonus = 0.1 if exp["years_experience"] >= 2.0 else 0.0
            recency_bonus = 0.15 if exp["is_recent"] else 0.0
            
            # Calculate weighted score
            entry_score = (
                0.3 * title_score +
                0.4 * responsibility_score +
                0.2 * tech_score +
                0.1 * duration_bonus
            ) * (1 + recency_bonus)
            
            entry_score = min(1.0, entry_score)
            
            experience_scores.append({
                "title": exp["title"],
                "company": exp["company"],
                "duration": exp["duration"],
                "years_experience": exp["years_experience"],
                "is_recent": exp["is_recent"],
                "component_scores": {
                    "title_similarity": title_score,
                    "responsibility_similarity": responsibility_score,
                    "technology_overlap": tech_score,
                    "duration_bonus": duration_bonus,
                    "recency_bonus": recency_bonus
                },
                "final_score": entry_score
            })
            
            total_relevance += entry_score
        
        average_relevance = total_relevance / len(work_history) if work_history else 0.0
        relevant_experience = len([exp for exp in experience_scores if exp["final_score"] > 0.5])
        
        return {
            "final_score": average_relevance * 100,
            "experience_entries": experience_scores,
            "summary": {
                "total_experience": len(work_history),
                "relevant_experience": relevant_experience,
                "average_relevance": average_relevance,
                "job_context": job_context
            }
        }
    
    def calculate_work_experience_score(self, job_description: str, resume_data: Dict) -> Dict:
        """Calculate comprehensive work experience relevancy score."""
        try:
            # Extract job context and work history
            job_context = self.extract_job_context_llm(job_description)
            work_history = self.extract_work_history(resume_data)
            
            # Calculate experience scores
            experience_results = self.calculate_experience_score(work_history, job_context)
            
            results = {
                "final_score": experience_results["final_score"],
                "job_context": job_context,
                "work_history": work_history,
                "experience_analysis": experience_results,
                "weights": {
                    "title_similarity": 0.3,
                    "responsibility_similarity": 0.4,
                    "technology_overlap": 0.2,
                    "duration_bonus": 0.1
                },
                "bonuses": {
                    "recent_experience": 0.15,
                    "long_relevant_experience": 0.10
                }
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Work experience scoring failed: {e}")
            return {
                "final_score": 0.0,
                "error": str(e),
                "job_context": {},
                "work_history": [],
                "experience_analysis": {}
            } 