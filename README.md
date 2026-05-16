# 🚀 AI Resume Analyzer & ATS Optimizer

A powerful, full-stack application that uses Google Gemini AI to analyze resumes, calculate ATS compatibility scores, and provide actionable feedback for job seekers.

![Main Interface Mockup](https://raw.githubusercontent.com/ruchikaul01/AI-Resume-Analyzer/main/public/favicon.svg)

## ✨ Features

- **📄 Resume Parsing**: Support for PDF and DOCX formats.
- **🎯 Target Role Analysis**: Tailored feedback based on a specific job role.
- **📊 7-Dimension ATS Scoring**:
    - Formatting Score
    - Keyword Relevance
    - Readability
    - Impact & Metrics
    - Grammar & Clarity
    - Technical Skill Matching
    - Action Verb Usage
- **🔍 Missing Keyword Detection**: Identifies skills, tools, and certifications you should add.
- **💡 Achievement Rewriting**: Transforms weak bullet points into high-impact, result-oriented statements.
- **🏁 Final Verdict**: Recruiter impression summary and hiring probability estimate.
- **🔄 Quota-Safe**: Built-in fallback system to ensure functionality even during high API traffic.

## 🛠️ Tech Stack

- **Frontend**: Vite + Vanilla JavaScript + Modern CSS (Deep Space Glassmorphism)
- **Backend**: FastAPI (Python)
- **AI**: Google Gemini AI (gemini-flash-lite)
- **Parsing**: Pdfminer.six & Python-Docx

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- Google AI Studio (Gemini) API Key

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/ruchikaul01/AI-Resume-Analyzer.git
   cd AI-Resume-Analyzer
   ```

2. **Setup Backend**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   
   # Install dependencies
   pip install fastapi uvicorn google-generativeai pdfminer.six python-docx python-dotenv
   
   # Create .env file
   echo "GEMINI_API_KEY=your_key_here" > .env
   ```

3. **Setup Frontend**
   ```bash
   npm install
   ```

### Running the App

1. **Start Backend**
   ```bash
   python -m uvicorn backend.main:app --reload --port 8000
   ```

2. **Start Frontend**
   ```bash
   npm run dev
   ```

Visit `http://localhost:5173` to start optimizing your resume!

## 📐 Architecture
Detailed system architecture can be viewed in [public/architecture.html](public/architecture.html).

## 📄 License
MIT License - feel free to use and modify for your own projects!
