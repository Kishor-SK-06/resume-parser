# README.md

## Web-Based Resume Parser

A web application that automatically extracts information from resumes (PDF/DOCX) and stores them in a database.

---

Quick Start

Prerequisites
- Python 3.7 or higher

Installation & Run

```bash
# 1. Install dependencies from requirements file
pip install -r requirements.txt

# 2. Run the application
python app.py
```

Access the Application
Open your browser and go to: **http://localhost:5000**

---

Project Files
```
resume-parser/
├── app.py              # Main application
├── parser.py           # Resume parsing logic
├── database.py         # Database operations
├── requirements.txt    # Dependencies list
├── templates/          # HTML files
│   └── index.html
└── uploads/            # Temporary upload folder (created automatically)
```

---

Dependencies (requirements.txt)
```
flask==2.3.3
pdfplumber==0.10.3
python-docx==1.1.0
```

---

That's it! Just **2 commands** and you're ready to go. 🎉
