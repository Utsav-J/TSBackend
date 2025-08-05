import json
import os
import sys
from typing import Dict, List, Tuple
from sentence_transformers import SentenceTransformer, util
import torch
import spacy
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SkillsMatcher:
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2", spacy_model: str = "en_core_web_sm"):
        """
        Initialize the skills matcher with embedding and NLP models.
        
        Args:
            embedding_model: Sentence transformer model for semantic matching
            spacy_model: spaCy model for NLP processing
        """
        try:
            self.embedding_model = SentenceTransformer(embedding_model)
        except Exception as e:
            print(f"Failed to load embedding model {embedding_model}: {e}")
            self.embedding_model = None
        
        try:
            self.nlp = spacy.load(spacy_model)
        except OSError:
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", spacy_model])
            self.nlp = spacy.load(spacy_model)
        
        # Initialize Gemini client for LLM-based skill extraction
        try:
            self.genai_client = genai.Client()
        except Exception as e:
            print(f"Failed to initialize Gemini client: {e}")
            self.genai_client = None
    
    def extract_job_skills_llm(self, job_description: str) -> Dict[str, List[str]]:
        """
        Extract skills from job description using LLM.
        
        Args:
            job_description: Job description text
            
        Returns:
            Dictionary with technical and soft skills
        """
        if not self.genai_client:
            return self._extract_job_skills_fallback(job_description)
        
        try:
            prompt = f"""
            Extract a list of required skills (technical and soft) from this job description in JSON format.
            Focus only on explicit skills mentioned in the requirements.
            
            Job Description:
            {job_description}
            
            Return the result in this exact JSON format:
            {{
              "technical_skills": ["skill1", "skill2", ...],
              "soft_skills": ["skill1", "skill2", ...]
            }}
            
            Only include skills that are explicitly mentioned or strongly implied in the job description.
            """
            
            response = self.genai_client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                },
            )
            
            # Parse the response
            try:
                skills_data = json.loads(response.text)
                return {
                    "technical_skills": skills_data.get("technical_skills", []),
                    "soft_skills": skills_data.get("soft_skills", [])
                }
            except json.JSONDecodeError:
                print("Failed to parse LLM response, using fallback method")
                return self._extract_job_skills_fallback(job_description)
                
        except Exception as e:
            print(f"LLM skill extraction failed: {e}")
            return self._extract_job_skills_fallback(job_description)
    
    def _extract_job_skills_fallback(self, job_description: str) -> Dict[str, List[str]]:
        """
        Fallback method for skill extraction using pattern matching and NLP.
        """
        skills = {
            "technical_skills": [],
            "soft_skills": []
        }
        
        # Common technical skill patterns
        tech_patterns = [
            r'\b(?:Python|Java|JavaScript|TypeScript|C\+\+|C#|Go|Rust|PHP|Ruby|Swift|Kotlin|Scala|R|MATLAB)\b',
            r'\b(?:React|Angular|Vue|Node\.js|Express|Django|Flask|FastAPI|Spring|Laravel|ASP\.NET)\b',
            r'\b(?:AWS|Azure|GCP|Google Cloud|Amazon Web Services|Docker|Kubernetes|Jenkins|Git)\b',
            r'\b(?:MongoDB|PostgreSQL|MySQL|Redis|Elasticsearch|DynamoDB|Oracle|SQL Server)\b',
            r'\b(?:Machine Learning|AI|Artificial Intelligence|Deep Learning|NLP|Computer Vision|Data Science)\b',
            r'\b(?:REST|API|GraphQL|Microservices|Serverless|Lambda|Terraform|Ansible)\b',
            r'\b(?:HTML|CSS|SASS|LESS|Bootstrap|Tailwind|jQuery|Webpack|Babel)\b',
            r'\b(?:Linux|Unix|Windows|macOS|Shell|Bash|PowerShell)\b'
        ]
        
        # Common soft skill patterns
        soft_patterns = [
            r'\b(?:Communication|Leadership|Teamwork|Problem Solving|Critical Thinking)\b',
            r'\b(?:Time Management|Project Management|Agile|Scrum|Kanban)\b',
            r'\b(?:Analytical|Creative|Innovative|Detail-oriented|Organized)\b',
            r'\b(?:Collaboration|Interpersonal|Presentation|Negotiation|Mentoring)\b',
            r'\b(?:Adaptability|Flexibility|Initiative|Self-motivated|Proactive)\b'
        ]
        
        import re
        
        # Extract technical skills
        for pattern in tech_patterns:
            matches = re.findall(pattern, job_description, re.IGNORECASE)
            skills["technical_skills"].extend(matches)
        
        # Extract soft skills
        for pattern in soft_patterns:
            matches = re.findall(pattern, job_description, re.IGNORECASE)
            skills["soft_skills"].extend(matches)
        
        # Remove duplicates
        skills["technical_skills"] = list(set(skills["technical_skills"]))
        skills["soft_skills"] = list(set(skills["soft_skills"]))
        
        return skills
    
    def extract_resume_skills(self, resume_data: Dict) -> Dict[str, List[str]]:
        """
        Extract skills from structured resume data.
        
        Args:
            resume_data: Structured resume data
            
        Returns:
            Dictionary with technical and soft skills
        """
        skills = {
            "technical_skills": [],
            "soft_skills": []
        }
        
        # Extract from skills section
        if "skills" in resume_data:
            resume_skills = resume_data["skills"]
            
            # Technical skills
            if "technical" in resume_skills:
                skills["technical_skills"].extend(resume_skills["technical"])
            
            # Tools (often technical)
            if "tools" in resume_skills:
                skills["technical_skills"].extend(resume_skills["tools"])
            
            # Languages (technical)
            if "languages" in resume_skills:
                skills["technical_skills"].extend(resume_skills["languages"])
            
            # Soft skills
            if "soft" in resume_skills:
                skills["soft_skills"].extend(resume_skills["soft"])
        
        # Extract from experience section
        if "experience" in resume_data:
            for exp in resume_data["experience"]:
                if "technologies" in exp:
                    skills["technical_skills"].extend(exp["technologies"])
        
        # Extract from projects section
        if "projects" in resume_data:
            for project in resume_data["projects"]:
                if "technologies" in project:
                    skills["technical_skills"].extend(project["technologies"])
        
        # Extract from certifications (often indicate technical skills)
        if "certifications" in resume_data:
            for cert in resume_data["certifications"]:
                if "name" in cert:
                    # Extract technical terms from certification names
                    cert_text = cert["name"].lower()
                    tech_terms = ["certified", "developer", "administrator", "engineer", "architect"]
                    if any(term in cert_text for term in tech_terms):
                        skills["technical_skills"].append(cert["name"])
        
        # Remove duplicates and normalize
        skills["technical_skills"] = self._normalize_skills(skills["technical_skills"])
        skills["soft_skills"] = self._normalize_skills(skills["soft_skills"])
        
        return skills
    
    def _normalize_skills(self, skills: List[str]) -> List[str]:
        """
        Normalize skills: lowercase, lemmatize, deduplicate.
        """
        normalized = []
        for skill in skills:
            if skill:
                # Lowercase and strip
                skill = skill.lower().strip()
                
                # Lemmatize using spaCy
                doc = self.nlp(skill)
                lemmatized = " ".join([token.lemma_ for token in doc if not token.is_stop and not token.is_punct])
                
                if lemmatized:
                    normalized.append(lemmatized)
        
        return list(set(normalized))
    
    def match_skills_semantic(self, job_skills: List[str], resume_skills: List[str], 
                            threshold: float = 0.75) -> Tuple[float, Dict]:
        """
        Match skills using semantic similarity.
        
        Args:
            job_skills: List of job skills
            resume_skills: List of resume skills
            threshold: Similarity threshold (0-1)
            
        Returns:
            Tuple of (match_percentage, detailed_results)
        """
        if not self.embedding_model or not job_skills or not resume_skills:
            return 0.0, {"score": 0.0, "matches": [], "details": []}
        
        try:
            # Encode skills to embeddings
            job_embeddings = self.embedding_model.encode(job_skills, convert_to_tensor=True)
            resume_embeddings = self.embedding_model.encode(resume_skills, convert_to_tensor=True)
            
            # Calculate cosine similarity
            similarity_scores = util.pytorch_cos_sim(job_embeddings, resume_embeddings)
            
            # Find best matches for each job skill
            matches = []
            match_details = []
            
            for i, job_skill in enumerate(job_skills):
                # Get similarity scores for this job skill
                job_similarities = similarity_scores[i]
                
                # Find best matching resume skill
                best_idx = torch.argmax(job_similarities).item()
                best_score = job_similarities[best_idx].item()
                
                if best_score >= threshold:
                    matches.append(job_skill)
                    match_details.append({
                        "job_skill": job_skill,
                        "resume_skill": resume_skills[best_idx],
                        "similarity_score": best_score
                    })
            
            semantic_score = len(matches) / len(job_skills) * 100 if job_skills else 0.0
            
            results = {
                "score": semantic_score,
                "matches": matches,
                "details": match_details,
                "match_count": len(matches),
                "total_job_skills": len(job_skills)
            }
            
            return semantic_score, results
            
        except Exception as e:
            print(f"Semantic skill matching failed: {e}")
            return 0.0, {"score": 0.0, "matches": [], "details": [], "error": str(e)}
    
    def calculate_skills_score(self, job_description: str, resume_data: Dict) -> Dict:
        """
        Calculate comprehensive skills matching score.
        
        Args:
            job_description: Job description text
            resume_data: Structured resume data
            
        Returns:
            Dictionary with skills matching results
        """
        # Step 1: Extract skills from job description
        job_skills = self.extract_job_skills_llm(job_description)
        
        # Step 2: Extract skills from resume
        resume_skills = self.extract_resume_skills(resume_data)
        
        # Step 3: Calculate technical skills match
        tech_score, tech_results = self.match_skills_semantic(
            job_skills["technical_skills"], 
            resume_skills["technical_skills"]
        )
        
        # Step 4: Calculate soft skills match
        soft_score, soft_results = self.match_skills_semantic(
            job_skills["soft_skills"], 
            resume_skills["soft_skills"]
        )
        
        # Step 5: Calculate weighted final score
        # Weight technical skills more heavily (80% vs 20%)
        final_score = 0.8 * tech_score + 0.2 * soft_score
        
        # Compile results
        results = {
            "final_score": final_score,
            "technical_skills": {
                "score": tech_score,
                "job_skills": job_skills["technical_skills"],
                "resume_skills": resume_skills["technical_skills"],
                "results": tech_results
            },
            "soft_skills": {
                "score": soft_score,
                "job_skills": job_skills["soft_skills"],
                "resume_skills": resume_skills["soft_skills"],
                "results": soft_results
            },
            "weights": {
                "technical": 0.8,
                "soft": 0.2
            },
            "summary": {
                "total_job_technical": len(job_skills["technical_skills"]),
                "total_job_soft": len(job_skills["soft_skills"]),
                "total_resume_technical": len(resume_skills["technical_skills"]),
                "total_resume_soft": len(resume_skills["soft_skills"]),
                "technical_matches": len(tech_results["matches"]),
                "soft_matches": len(soft_results["matches"])
            }
        }
        
        return results 