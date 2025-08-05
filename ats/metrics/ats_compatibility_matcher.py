import re
import json
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class ATSCompatibilityMatcher:
    def __init__(self):
        """Initialize the ATS compatibility matcher."""
        
        # Define required sections and their validation rules
        self.required_sections = {
            "contact": {
                "required_fields": ["email", "phone"],
                "optional_fields": ["name", "address", "linkedin"],
                "min_fields": 2
            },
            "experience": {
                "required_fields": ["title", "company"],
                "optional_fields": ["duration", "description", "responsibilities", "technologies"],
                "min_entries": 1,
                "min_description_length": 20,
                "max_description_length": 1000
            },
            "education": {
                "required_fields": ["degree", "institution"],
                "optional_fields": ["field", "year", "gpa"],
                "min_entries": 1
            },
            "skills": {
                "required_fields": [],
                "optional_fields": ["technical_skills", "soft_skills", "tools_technologies"],
                "min_skills": 3
            }
        }
        
        # Standard section title variations
        self.standard_section_titles = {
            "contact": ["contact", "contact information", "personal information", "personal details"],
            "experience": ["experience", "work experience", "employment", "work history", "professional experience"],
            "education": ["education", "academic", "qualifications", "degrees"],
            "skills": ["skills", "technical skills", "competencies", "expertise", "capabilities"]
        }
        
        # Suspicious patterns to detect
        self.suspicious_patterns = {
            "emojis": r'[😀-🙏🌀-🗿🚀-🛿🦀-🧿]',
            "excessive_special_chars": r'[*#@!]{3,}',
            "excessive_caps": r'[A-Z]{5,}',
            "excessive_punctuation": r'[!?]{3,}',
            "urls": r'https?://\S+',
            "excessive_spaces": r'\s{3,}',
            "non_ascii_chars": r'[^\x00-\x7F]+'
        }
    
    def check_section_presence(self, resume_data: Dict) -> Tuple[int, List[str]]:
        """
        Check if all required sections are present in the resume.
        
        Args:
            resume_data: Structured resume data
            
        Returns:
            Tuple of (score_deduction, list_of_issues)
        """
        score_deduction = 0
        issues = []
        
        for section_name, section_config in self.required_sections.items():
            if section_name not in resume_data or not resume_data[section_name]:
                score_deduction += 10
                issues.append(f"Missing section: {section_name}")
            else:
                # Check if section has content
                section_data = resume_data[section_name]
                if isinstance(section_data, list) and len(section_data) == 0:
                    score_deduction += 10
                    issues.append(f"Empty section: {section_name}")
                elif isinstance(section_data, dict) and not section_data:
                    score_deduction += 10
                    issues.append(f"Empty section: {section_name}")
        
        return score_deduction, issues
    
    def check_section_completeness(self, resume_data: Dict) -> Tuple[int, List[str]]:
        """
        Check if each section has sufficient detail and required fields.
        
        Args:
            resume_data: Structured resume data
            
        Returns:
            Tuple of (score_deduction, list_of_issues)
        """
        score_deduction = 0
        issues = []
        
        # Check contact section
        if "contact" in resume_data and resume_data["contact"]:
            contact_data = resume_data["contact"]
            required_fields = self.required_sections["contact"]["required_fields"]
            min_fields = self.required_sections["contact"]["min_fields"]
            
            present_fields = 0
            for field in required_fields:
                if field in contact_data and contact_data[field]:
                    present_fields += 1
            
            if present_fields < min_fields:
                score_deduction += 5
                issues.append(f"Incomplete contact section: missing required fields")
        
        # Check experience section
        if "experience" in resume_data and resume_data["experience"]:
            experience_data = resume_data["experience"]
            if not isinstance(experience_data, list):
                score_deduction += 5
                issues.append("Experience section should be a list of job entries")
            else:
                min_entries = self.required_sections["experience"]["min_entries"]
                if len(experience_data) < min_entries:
                    score_deduction += 5
                    issues.append(f"Insufficient experience entries: {len(experience_data)} < {min_entries}")
                
                # Check each experience entry
                for i, exp in enumerate(experience_data):
                    if not isinstance(exp, dict):
                        continue
                    
                    # Check required fields
                    required_fields = self.required_sections["experience"]["required_fields"]
                    for field in required_fields:
                        if field not in exp or not exp[field]:
                            score_deduction += 2
                            issues.append(f"Experience {i+1}: missing {field}")
                    
                    # Check description length
                    if "description" in exp:
                        desc_length = len(str(exp["description"]))
                        min_length = self.required_sections["experience"]["min_description_length"]
                        max_length = self.required_sections["experience"]["max_description_length"]
                        
                        if desc_length < min_length:
                            score_deduction += 3
                            issues.append(f"Experience {i+1}: description too short ({desc_length} chars)")
                        elif desc_length > max_length:
                            score_deduction += 3
                            issues.append(f"Experience {i+1}: description too long ({desc_length} chars)")
        
        # Check education section
        if "education" in resume_data and resume_data["education"]:
            education_data = resume_data["education"]
            if not isinstance(education_data, list):
                score_deduction += 5
                issues.append("Education section should be a list of education entries")
            else:
                min_entries = self.required_sections["education"]["min_entries"]
                if len(education_data) < min_entries:
                    score_deduction += 5
                    issues.append(f"Insufficient education entries: {len(education_data)} < {min_entries}")
                
                # Check each education entry
                for i, edu in enumerate(education_data):
                    if not isinstance(edu, dict):
                        continue
                    
                    required_fields = self.required_sections["education"]["required_fields"]
                    for field in required_fields:
                        if field not in edu or not edu[field]:
                            score_deduction += 2
                            issues.append(f"Education {i+1}: missing {field}")
        
        # Check skills section
        if "skills" in resume_data and resume_data["skills"]:
            skills_data = resume_data["skills"]
            min_skills = self.required_sections["skills"]["min_skills"]
            
            total_skills = 0
            if isinstance(skills_data, dict):
                for skill_type, skill_list in skills_data.items():
                    if isinstance(skill_list, list):
                        total_skills += len(skill_list)
            elif isinstance(skills_data, list):
                total_skills = len(skills_data)
            
            if total_skills < min_skills:
                score_deduction += 5
                issues.append(f"Insufficient skills: {total_skills} < {min_skills}")
        
        return score_deduction, issues
    
    def check_section_structure(self, resume_data: Dict) -> Tuple[int, List[str]]:
        """
        Check if section titles and structure follow conventional formats.
        
        Args:
            resume_data: Structured resume data
            
        Returns:
            Tuple of (score_deduction, list_of_issues)
        """
        score_deduction = 0
        issues = []
        
        # Check if section names follow standard conventions
        for section_name in resume_data.keys():
            if section_name not in self.standard_section_titles:
                # Check if it's a variation of a standard section
                found_standard = False
                for standard_name, variations in self.standard_section_titles.items():
                    if section_name.lower() in variations:
                        found_standard = True
                        break
                
                if not found_standard:
                    score_deduction += 2
                    issues.append(f"Unconventional section name: {section_name}")
        
        # Check field structure in experience entries
        if "experience" in resume_data and resume_data["experience"]:
            experience_data = resume_data["experience"]
            if isinstance(experience_data, list):
                for i, exp in enumerate(experience_data):
                    if isinstance(exp, dict):
                        # Check for standard job fields
                        standard_fields = ["title", "company", "duration", "description", "responsibilities"]
                        non_standard_fields = [field for field in exp.keys() if field not in standard_fields]
                        
                        if len(non_standard_fields) > 2:  # Allow some flexibility
                            score_deduction += 1
                            issues.append(f"Experience {i+1}: contains non-standard fields: {non_standard_fields[:3]}")
        
        return score_deduction, issues
    
    def check_content_quality(self, resume_data: Dict) -> Tuple[int, List[str]]:
        """
        Check for suspicious patterns and content quality issues.
        
        Args:
            resume_data: Structured resume data
            
        Returns:
            Tuple of (score_deduction, list_of_issues)
        """
        score_deduction = 0
        issues = []
        
        # Convert resume data to string for pattern matching
        resume_text = json.dumps(resume_data, ensure_ascii=False)
        
        # Check for suspicious patterns
        for pattern_name, pattern in self.suspicious_patterns.items():
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            if matches:
                if pattern_name == "emojis":
                    score_deduction += 10
                    issues.append(f"Contains emojis: {len(matches)} found")
                elif pattern_name == "excessive_special_chars":
                    score_deduction += 8
                    issues.append(f"Excessive special characters: {len(matches)} patterns found")
                elif pattern_name == "excessive_caps":
                    score_deduction += 5
                    issues.append(f"Excessive capitalization: {len(matches)} patterns found")
                elif pattern_name == "excessive_punctuation":
                    score_deduction += 5
                    issues.append(f"Excessive punctuation: {len(matches)} patterns found")
                elif pattern_name == "urls":
                    score_deduction += 3
                    issues.append(f"Contains URLs: {len(matches)} found")
                elif pattern_name == "excessive_spaces":
                    score_deduction += 2
                    issues.append(f"Excessive spacing: {len(matches)} patterns found")
                elif pattern_name == "non_ascii_chars":
                    score_deduction += 5
                    issues.append(f"Non-ASCII characters: {len(matches)} found")
        
        # Check for specific content issues in experience descriptions
        if "experience" in resume_data and resume_data["experience"]:
            experience_data = resume_data["experience"]
            if isinstance(experience_data, list):
                for i, exp in enumerate(experience_data):
                    if isinstance(exp, dict) and "description" in exp:
                        description = str(exp["description"])
                        
                        # Check for overly generic descriptions
                        generic_phrases = [
                            "responsible for", "duties include", "worked on",
                            "helped with", "assisted with", "participated in"
                        ]
                        
                        generic_count = sum(1 for phrase in generic_phrases if phrase.lower() in description.lower())
                        if generic_count > 2:
                            score_deduction += 3
                            issues.append(f"Experience {i+1}: overly generic description")
                        
                        # Check for repetitive content
                        words = description.lower().split()
                        if len(words) > 10:
                            word_freq = {}
                            for word in words:
                                if len(word) > 3:  # Skip short words
                                    word_freq[word] = word_freq.get(word, 0) + 1
                            
                            max_freq = max(word_freq.values()) if word_freq else 0
                            if max_freq > len(words) * 0.3:  # More than 30% repetition
                                score_deduction += 2
                                issues.append(f"Experience {i+1}: repetitive content")
        
        return score_deduction, issues
    
    def calculate_ats_compatibility_score(self, resume_data: Dict) -> Dict:
        """
        Calculate comprehensive ATS compatibility score.
        
        Args:
            resume_data: Structured resume data
            
        Returns:
            Dictionary with ATS compatibility results
        """
        try:
            # Start with full score
            final_score = 100
            all_issues = []
            
            # Check section presence
            presence_deduction, presence_issues = self.check_section_presence(resume_data)
            final_score -= presence_deduction
            all_issues.extend(presence_issues)
            
            # Check section completeness
            completeness_deduction, completeness_issues = self.check_section_completeness(resume_data)
            final_score -= completeness_deduction
            all_issues.extend(completeness_issues)
            
            # Check section structure
            structure_deduction, structure_issues = self.check_section_structure(resume_data)
            final_score -= structure_deduction
            all_issues.extend(structure_issues)
            
            # Check content quality
            quality_deduction, quality_issues = self.check_content_quality(resume_data)
            final_score -= quality_deduction
            all_issues.extend(quality_issues)
            
            # Ensure score doesn't go below 0
            final_score = max(0, final_score)
            
            # Categorize issues by severity
            critical_issues = [issue for issue in all_issues if "Missing section" in issue or "emojis" in issue]
            major_issues = [issue for issue in all_issues if "Incomplete" in issue or "Excessive" in issue]
            minor_issues = [issue for issue in all_issues if issue not in critical_issues and issue not in major_issues]
            
            # Generate recommendations
            recommendations = self._generate_recommendations(all_issues, final_score)
            
            results = {
                "final_score": final_score,
                "total_issues": len(all_issues),
                "critical_issues": len(critical_issues),
                "major_issues": len(major_issues),
                "minor_issues": len(minor_issues),
                "all_issues": all_issues,
                "issue_breakdown": {
                    "critical": critical_issues,
                    "major": major_issues,
                    "minor": minor_issues
                },
                "deductions": {
                    "section_presence": presence_deduction,
                    "section_completeness": completeness_deduction,
                    "section_structure": structure_deduction,
                    "content_quality": quality_deduction
                },
                "recommendations": recommendations,
                "compatibility_level": self._get_compatibility_level(final_score)
            }
            
            return results
            
        except Exception as e:
            logger.error(f"ATS compatibility scoring failed: {e}")
            return {
                "final_score": 0,
                "error": str(e),
                "all_issues": ["Error during compatibility analysis"],
                "recommendations": ["Please check resume data format"]
            }
    
    def _generate_recommendations(self, issues: List[str], score: float) -> List[str]:
        """
        Generate recommendations based on detected issues.
        
        Args:
            issues: List of detected issues
            score: Final compatibility score
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Check for missing sections
        missing_sections = [issue for issue in issues if "Missing section" in issue]
        if missing_sections:
            recommendations.append("Add missing required sections: " + ", ".join([issue.split(": ")[1] for issue in missing_sections]))
        
        # Check for incomplete sections
        incomplete_sections = [issue for issue in issues if "Incomplete" in issue or "Insufficient" in issue]
        if incomplete_sections:
            recommendations.append("Complete incomplete sections with required information")
        
        # Check for content quality issues
        if any("emojis" in issue for issue in issues):
            recommendations.append("Remove emojis and special characters")
        
        if any("Excessive" in issue for issue in issues):
            recommendations.append("Use standard formatting and avoid excessive special characters")
        
        if any("generic" in issue for issue in issues):
            recommendations.append("Use specific, action-oriented descriptions instead of generic phrases")
        
        # General recommendations based on score
        if score < 50:
            recommendations.append("Major restructuring needed for ATS compatibility")
        elif score < 70:
            recommendations.append("Moderate improvements needed for better ATS parsing")
        elif score < 90:
            recommendations.append("Minor improvements recommended for optimal ATS compatibility")
        else:
            recommendations.append("Resume is well-structured for ATS systems")
        
        return recommendations[:5]  # Limit to top 5 recommendations
    
    def _get_compatibility_level(self, score: float) -> str:
        """
        Get compatibility level based on score.
        
        Args:
            score: Final compatibility score
            
        Returns:
            Compatibility level string
        """
        if score >= 90:
            return "Excellent"
        elif score >= 80:
            return "Good"
        elif score >= 70:
            return "Fair"
        elif score >= 50:
            return "Poor"
        else:
            return "Very Poor" 