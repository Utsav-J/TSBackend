import os
import sys
import json
script_dir = os.path.dirname(os.path.dirname(__file__))
sys.path.append(script_dir)   
model_config_path = os.path.join(script_dir, "config", "model_config.json")

from models.models import ParsedResume 
from google import genai
from dotenv import load_dotenv
load_dotenv()

with open(model_config_path, "r", encoding="utf-8") as f:
    model_config = json.load(f)

def enhance_resume_data(raw_resume_text:str):
    client = genai.Client()

    response = client.models.generate_content(
        model=model_config.get('MODEL_NAME'),
        contents=model_config.get("SYSTEM_PROMPT").format(raw_resume_text),
        config={
            "response_mime_type": "application/json",
            "response_schema": ParsedResume,
        },
    )
    print(response.text)
    return response

if __name__ == "__main__":
    ip = """
    {
        "summary": "Summary\nComputer Science student and Full-Stack App Developer skilled in building robust, AI powered applications using\nmodern frameworks and industry standards.",
        "education": "Education\nSRM Institute of Science and Technology August, 2022 Present\nB.Tech in Computer Science and Engineering CGPA: 9.92\n Accepted into full-ride COMPEX scholarship program (6% acceptance rate).\n Served as International Student Ambassador for Nepal, facilitating cross-cultural engagement and achieving\na 98% response rate on inquiries, which led to a 15% reduction in unresolved issues and improved student\nsatisfaction.",
        "experience": "Experience\nSamsung PRISM Remote\nPRISM Intern August, 2024 April 2025\n Leda4-memberAgileteamtodesign,develop,anddeployafull-stackAI-poweredcross-platformimageediting\npipeline using Generative AI models.\n Solved a high-complexity (Level 9) problem within Agile sprints, delivering the project ahead of schedule.\n Integrated REST APIs, cloud storage, and prompt engineering to boost AI image processing speed by 55%,\nhandling 400+ requests per minute across devices.\n Optimized backend workflows for feedback submissions, improving data efficiency by 30% and increasing user\nengagement.\n Spearheadeddemosandusabilitytesting,achieving93%positivefeedbackandboostingstakeholderconfidence.",
        "projects": "Projects\nExamEdge: Resources, Quizzes and Mentor Support GitHub Repo 2\n Developed a cross-platform Flutter + FastAPI app used by over 500 students to upload PDFs/PPTs and\nreceive AI-generated insights, MCQs, contextual Q&A, and curated resources, reducing manual study time by\n6 hours per week.\n Integrated Gemma LLMs into a RAG pipeline delivering citation-backed document Q&A with 90%+ answer\naccuracy, increasing student engagement by 250+ active users monthly (25% growth).\n Built a mentor recommendation engine that connected 200+ students with relevant educators, improving\npersonalized learning satisfaction scores by 30%.\n Deployed the platform on AWS EC2 using Docker and Jenkins CI/CD, ensuring 99.9% uptime for over 1,500\ndaily active users.\n Achieved processing latency under 10 seconds, reducing average user wait time by 4 minutes (40%).\nFootAlyze: AI/ML-based Football Analysis System GitHub Repo 2\n Developed a computer vision system using YOLOv8 and OpenCV for real-time detection of players, referees,\nand the ball, achieving 90% accuracy.\n Improvedteamdetectionaccuracyby25%throughfine-tuningandapplyingKMeansclusteringforcolor-based\nteam assignment.\n Implemented optical flow for accurate camera movement transformation, achieving 89% estimation accuracy\nin test environments.",
        "skills": "Skills\nProgramming Languages: Dart, Python, C, C++, SQL, TypeScript, Bash\nFrameworks & Libraries: Flutter, Angular, FastAPI, Hugging Face, LangChain, NumPy, Pandas, Matplotlib\nTools & Databases: MongoDB, Git, Docker, AWS EC2, Terraform, Ansible, Postman, Firebase\nAreas of Expertise: Full Stack App Development, Object-Oriented Programming (OOP), RESTful API Design,\nGenerative AI, Prompt Engineering, Large Language Models (LLMs), RAG Pipelines, Software Development Life\nCycle (SDLC), Data Structures and Algorithms, UI/UX Design",
        "certifications": "Certifications\nMongoDB Associate Developer MongoDB University August, 2024\nServiceNow Certified System Administrator - ServiceNow October, 2024\nServiceNow Certified Application Developer - ServiceNow May, 2025",
        "misc_6": "MongoDB Associate Developer MongoDB University August, 2024\nServiceNow Certified System Administrator - ServiceNow October, 2024\nServiceNow Certified Application Developer - ServiceNow May, 2025"
    },
    {
        "email": "utsavjaiswal2004@gmail.com",
        "phone": "+91 7892509546",
        "name": "Utsav Jaiswal"
    }
    """
    res = enhance_resume_data(ip)
    # print(res)