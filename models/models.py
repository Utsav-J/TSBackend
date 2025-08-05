from typing import List, Optional
from pydantic import BaseModel


class Contact(BaseModel):
    email: Optional[str]
    phone: Optional[str]
    linkedin: Optional[str]
    github: Optional[str]
    portfolio: Optional[str]
    location: Optional[str]


class Skills(BaseModel):
    technical: Optional[List[str]]
    soft: Optional[List[str]]
    tools: Optional[List[str]]
    languages: Optional[List[str]]


class EducationItem(BaseModel):
    degree: Optional[str]
    field: Optional[str]
    institution: str
    location: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]
    gpa: Optional[str]


class ExperienceItem(BaseModel):
    title: str
    company: str
    location: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]
    responsibilities: Optional[List[str]]
    technologies: Optional[List[str]]


class ProjectItem(BaseModel):
    name: str
    description: Optional[str]
    technologies: Optional[List[str]]
    link: Optional[str]  # Changed from HttpUrl to str


class CertificationItem(BaseModel):
    name: str
    issuer: Optional[str]
    date: Optional[str]


class AwardItem(BaseModel):
    title: Optional[str]
    issuer: Optional[str]
    year: Optional[str]


class ParsedResume(BaseModel):
    name: Optional[str]
    contact: Optional[Contact]
    summary: Optional[str]
    skills: Optional[Skills]
    education: Optional[List[EducationItem]]
    experience: Optional[List[ExperienceItem]]
    projects: Optional[List[ProjectItem]]
    certifications: Optional[List[CertificationItem]]
    awards: Optional[List[AwardItem]]
    interests: Optional[List[str]]
    # raw_text: str
