import spacy
import json
from typing import List, Dict, Set
from keybert import KeyBERT
import re
from collections import defaultdict

class KeywordExtractor:
    def __init__(self, model_name: str = "en_core_web_sm"):
        """
        Initialize the keyword extractor with spaCy and KeyBERT models.
        
        Args:
            model_name: spaCy model name to use for NLP processing
        """
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            # If model not found, download it
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", model_name])
            self.nlp = spacy.load(model_name)
        
        self.kw_model = KeyBERT()
        
    def extract_job_keywords(self, job_description: str, use_llm: bool = False) -> Dict[str, List[str]]:
        """
        Extract keywords from job description using multiple methods.
        
        Args:
            job_description: The job description text
            use_llm: Whether to use LLM-based extraction (requires additional setup)
            
        Returns:
            Dictionary containing different types of keywords
        """
        keywords = {
            "technical_skills": [],
            "tools_technologies": [],
            "soft_skills": [],
            "certifications": [],
            "action_verbs": [],
            "general_keywords": []
        }
        
        # Method 1: spaCy-based extraction
        doc = self.nlp(job_description.lower())
        
        # Extract technical skills and tools (nouns, proper nouns)
        for token in doc:
            if token.pos_ in ["NOUN", "PROPN"] and not token.is_stop:
                if len(token.text) > 2:  # Filter out very short tokens
                    keywords["technical_skills"].append(token.lemma_)
        
        # Extract action verbs
        for token in doc:
            if token.pos_ == "VERB" and not token.is_stop:
                keywords["action_verbs"].append(token.lemma_)
        
        # Method 2: KeyBERT extraction
        try:
            keybert_keywords = self.kw_model.extract_keywords(
                job_description, 
                keyphrase_ngram_range=(1, 3), 
                stop_words='english',
                use_maxsum=True,
                nr_candidates=20,
                top_k=10
            )
            keywords["general_keywords"] = [kw[0] for kw in keybert_keywords]
        except Exception as e:
            print(f"KeyBERT extraction failed: {e}")
        
        # Method 3: Pattern-based extraction for specific terms
        self._extract_pattern_based_keywords(job_description, keywords)
        
        # Method 4: LLM-based extraction (if enabled)
        if use_llm:
            llm_keywords = self._extract_llm_keywords(job_description)
            for key, value in llm_keywords.items():
                if key in keywords:
                    keywords[key].extend(value)
        
        # Remove duplicates and clean up
        for key in keywords:
            keywords[key] = list(set(keywords[key]))
        
        return keywords
    
    def extract_resume_keywords(self, resume_data: Dict) -> Dict[str, List[str]]:
        """
        Extract keywords from structured resume data.
        
        Args:
            resume_data: Structured resume data in the format from the JSON file
            
        Returns:
            Dictionary containing different types of keywords
        """
        keywords = {
            "technical_skills": [],
            "tools_technologies": [],
            "soft_skills": [],
            "certifications": [],
            "action_verbs": [],
            "general_keywords": []
        }
        
        # Extract from skills section
        if "skills" in resume_data:
            skills = resume_data["skills"]
            
            # Technical skills
            if "technical" in skills:
                keywords["technical_skills"].extend(skills["technical"])
            
            # Tools
            if "tools" in skills:
                keywords["tools_technologies"].extend(skills["tools"])
            
            # Languages
            if "languages" in skills:
                keywords["technical_skills"].extend(skills["languages"])
            
            # Soft skills
            if "soft" in skills:
                keywords["soft_skills"].extend(skills["soft"])
        
        # Extract from experience section
        if "experience" in resume_data:
            for exp in resume_data["experience"]:
                # Extract from responsibilities
                if "responsibilities" in exp:
                    for resp in exp["responsibilities"]:
                        doc = self.nlp(resp.lower())
                        for token in doc:
                            if token.pos_ == "VERB" and not token.is_stop:
                                keywords["action_verbs"].append(token.lemma_)
                
                # Extract from technologies
                if "technologies" in exp:
                    keywords["tools_technologies"].extend(exp["technologies"])
        
        # Extract from projects section
        if "projects" in resume_data:
            for project in resume_data["projects"]:
                if "technologies" in project:
                    keywords["tools_technologies"].extend(project["technologies"])
                
                # Extract from project description
                if "description" in project:
                    doc = self.nlp(project["description"].lower())
                    for token in doc:
                        if token.pos_ in ["NOUN", "PROPN"] and not token.is_stop:
                            if len(token.text) > 2:
                                keywords["technical_skills"].append(token.lemma_)
        
        # Extract from summary
        if "summary" in resume_data:
            doc = self.nlp(resume_data["summary"].lower())
            for token in doc:
                if token.pos_ in ["NOUN", "PROPN"] and not token.is_stop:
                    if len(token.text) > 2:
                        keywords["general_keywords"].append(token.lemma_)
        
        # Extract from certifications
        if "certifications" in resume_data:
            for cert in resume_data["certifications"]:
                if "name" in cert:
                    keywords["certifications"].append(cert["name"])
        
        # Remove duplicates and clean up
        for key in keywords:
            keywords[key] = list(set(keywords[key]))
        
        return keywords
    
    def _extract_pattern_based_keywords(self, text: str, keywords: Dict[str, List[str]]):
        """
        Extract keywords using regex patterns for specific terms.
        """
        # Common technical terms patterns
        tech_patterns = [
            r'\b(?:AWS|Azure|GCP|Google Cloud|Amazon Web Services)\b',
            r'\b(?:Python|Java|JavaScript|TypeScript|C\+\+|C#|Go|Rust|PHP|Ruby|Swift|Kotlin)\b',
            r'\b(?:React|Angular|Vue|Node\.js|Express|Django|Flask|FastAPI|Spring|Laravel)\b',
            r'\b(?:Docker|Kubernetes|Jenkins|Git|GitHub|GitLab|CI/CD)\b',
            r'\b(?:MongoDB|PostgreSQL|MySQL|Redis|Elasticsearch|DynamoDB)\b',
            r'\b(?:Machine Learning|AI|Artificial Intelligence|Deep Learning|NLP|Computer Vision)\b',
            r'\b(?:REST|API|GraphQL|Microservices|Serverless|Lambda)\b'
        ]
        
        for pattern in tech_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            keywords["technical_skills"].extend(matches)
        
        # Certification patterns
        cert_patterns = [
            r'\b(?:AWS Certified|Azure Certified|Google Certified|Cisco Certified|PMP|Scrum Master)\b',
            r'\b(?:Certified|Certification|License)\b'
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            keywords["certifications"].extend(matches)
    
    def _extract_llm_keywords(self, job_description: str) -> Dict[str, List[str]]:
        """
        Extract keywords using LLM (placeholder for future implementation).
        This would integrate with your existing LLM setup.
        """
        # TODO: Implement LLM-based keyword extraction
        # This would use your existing LLM configuration to extract structured keywords
        return {}
    
    def preprocess_keywords(self, keywords: List[str]) -> List[str]:
        """
        Preprocess keywords: lowercase, lemmatize, remove stopwords and punctuation.
        """
        processed = []
        for keyword in keywords:
            doc = self.nlp(keyword.lower().strip())
            # Remove stopwords and punctuation, lemmatize
            tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct]
            if tokens:
                processed.append(" ".join(tokens))
        return list(set(processed)) 