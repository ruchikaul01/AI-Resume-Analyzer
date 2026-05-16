import os
import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import google.generativeai as genai
from pdfminer.high_level import extract_text as extract_pdf_text
import docx
from dotenv import load_dotenv
import io

load_dotenv()

app = FastAPI()

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
# In a real app, you'd get this from env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Warning: GEMINI_API_KEY not found in environment variables.")

def extract_text_from_pdf(content: bytes):
    try:
        # pdfminer expects a file-like object
        fp = io.BytesIO(content)
        text = extract_pdf_text(fp)
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract text from PDF: {str(e)}")

def extract_text_from_docx(content: bytes):
    try:
        fp = io.BytesIO(content)
        doc = docx.Document(fp)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract text from DOCX: {str(e)}")

@app.get("/")
async def root():
    return {"message": "AI Resume Builder API is running"}

@app.get("/health")
async def health():
    return {"status": "healthy", "model": "gemini-2.0-flash"}

@app.post("/analyze")
async def analyze_resume(
    file: UploadFile = File(...),
    role: str = Form(...)
):
    # Read file content
    content = await file.read()
    filename = file.filename.lower()
    
    # Extract text
    if filename.endswith(".pdf"):
        resume_text = extract_text_from_pdf(content)
    elif filename.endswith(".docx"):
        resume_text = extract_text_from_docx(content)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF or DOCX.")

    if not GEMINI_API_KEY:
        # Mock response if no API key
        return {
            "score": 75,
            "formatting_score": 80,
            "keyword_score": 70,
            "readability_score": 85,
            "impact_score": 65,
            "ats_summary": "No API Key provided. This is a mock response demonstrating the UI.",
            "missing_keywords": {
                "technical_skills": ["Python", "TensorFlow"],
                "tools": ["Docker", "AWS"],
                "action_verbs": ["Orchestrated", "Spearheaded"],
                "certifications": ["AWS Certified Solutions Architect"]
            },
            "detailed_evaluation": {
                "clarity": "High",
                "structure": "Professional",
                "grammar": "No errors found",
                "achievements": "Needs more numbers",
                "technical_skills": "Strong matching",
                "measurable_impact": "Medium",
                "action_verbs": "Could be stronger",
                "formatting_consistency": "Excellent"
            },
            "improvements": [
                "Quantify your impact in the lead developer role.",
                "Add a professional summary at the top.",
                "Increase keyword density for Cloud technologies.",
                "Ensure consistent date formatting throughout.",
                "Highlight leadership experience more prominently."
            ],
            "sections_to_add": ["Professional Summary", "Cloud Certifications"],
            "sections_to_remove": ["Irrelevant high school experience"],
            "recruiter_impression": "Strong candidate with solid technical foundations but lacks clear measurable impact in recent roles.",
            "hiring_probability": 65,
            "bullet_points": [
                {
                    "before": "Did some coding in Python.",
                    "after": "Developed scalable backend services using Python, reducing latency by 20% and improving throughput by 15%."
                },
                {
                    "before": "Worked on dashboards.",
                    "after": "Engineered real-time analytics dashboards for stakeholders, increasing data visibility and reporting efficiency by 35%."
                }
            ]
        }

    # Prepare Prompt
    prompt = f"""
    You are an expert recruiter and ATS (Applicant Tracking System) optimizer.
    Analyze the following resume text for the target role: "{role}"
    
    Resume Text:
    {resume_text}
    
    Provide a detailed analysis in JSON format with the following keys:
    - score: (Integer 0-100) overall ATS compatibility score.
    - formatting_score: (Integer 0-100)
    - keyword_score: (Integer 0-100)
    - readability_score: (Integer 0-100)
    - impact_score: (Integer 0-100)
    - ats_summary: (String)
    
    - missing_keywords: (Object) with categories: technical_skills, tools, action_verbs, certifications.
        
    - detailed_evaluation: (Object) feedback on: clarity, structure, grammar, achievements, technical_skills, measurable_impact, action_verbs, formatting_consistency.

    - improvements: (List of at least 5 Strings) top 5 actionable improvements.
    - sections_to_add: (List of Strings)
    - sections_to_remove: (List of Strings)
    - recruiter_impression: (String) 1-2 sentences.
    - hiring_probability: (Integer 0-100)
    
    - bullet_points: (List of Objects) Rewrite weak bullets into strong achievement-oriented bullets with metrics.
        - before: (String) original
        - after: (String) improved version
    
    Only return valid JSON.
    """

    try:
        model = genai.GenerativeModel('gemini-flash-lite-latest')
        response = model.generate_content(prompt)
        
        # Clean response if it contains markdown code blocks
        text_response = response.text
        if "```json" in text_response:
            text_response = text_response.split("```json")[1].split("```")[0].strip()
        elif "```" in text_response:
            text_response = text_response.split("```")[1].split("```")[0].strip()
            
        analysis = json.loads(text_response)
        return analysis
    except Exception as e:
        print(f"AI Error: {str(e)}")
        # Fallback to mock data if quota exceeded or other API error
        if "quota" in str(e).lower() or "429" in str(e):
             print("Quota exceeded, returning mock data for demonstration.")
             return {
                "score": 82,
                "formatting_score": 88,
                "keyword_score": 75,
                "readability_score": 90,
                "impact_score": 70,
                "ats_summary": "RATE LIMIT REACHED (MOCK DATA): Your resume shows strong technical foundations but needs more quantifiable achievements.",
                "missing_keywords": {
                    "technical_skills": ["CI/CD", "Kubernetes", "GraphQL"],
                    "tools": ["Jira", "Jenkins"],
                    "action_verbs": ["Optimized", "Architected"],
                    "certifications": ["Google Cloud Professional Developer"]
                },
                "detailed_evaluation": {
                    "clarity": "Good", "structure": "Clean", "grammar": "Perfect",
                    "achievements": "Needs metrics", "technical_skills": "Relevant",
                    "measurable_impact": "Low", "action_verbs": "Moderate", "formatting_consistency": "High"
                },
                "improvements": [
                    "Add percentages to your project results.",
                    "Include a dedicated skills section.",
                    "Use more action verbs in your experience.",
                    "Remove outdated volunteer work.",
                    "Highlight your contributions to open source."
                ],
                "sections_to_add": ["Projects", "Certifications"],
                "sections_to_remove": ["Old experience"],
                "recruiter_impression": "Highly qualified candidate with clear potential.",
                "hiring_probability": 78,
                "bullet_points": [
                    {"before": "Helped with the app.", "after": "Spearheaded the development of a core module, improving application performance by 25%."}
                ]
             }
        raise HTTPException(status_code=500, detail=f"AI Analysis failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
