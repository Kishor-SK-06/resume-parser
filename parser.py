import pdfplumber
import docx
import re
from typing import Dict, List

class ResumeParser:
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"PDF extraction failed: {e}")
        return text

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            print(f"DOCX extraction failed: {e}")
            return ""

    def extract_email(self, text: str) -> str:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else ""

    def extract_phone(self, text: str) -> str:
        """Extract complete phone number from text"""
        # Comprehensive phone number patterns
        phone_patterns = [
            # International format: +91 12345 67890 or +911234567890
            r'\+91[-.\s]?\d{5}[-.\s]?\d{5}',
            r'\+91[-.\s]?\d{10}',
            
            # Indian formats: 12345 67890, 1234567890, 01234567890
            r'\b\d{5}[-.\s]?\d{5}\b',
            r'\b\d{10}\b',
            r'\b0\d{10}\b',
            
            # With parentheses and spaces: (123) 456-7890, 123-456-7890
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            
            # General international: +1 (123) 456-7890
            r'\+\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        ]
        
        for pattern in phone_patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                phone_number = match.group()
                # Clean and validate the phone number
                clean_phone = self.clean_phone_number(phone_number)
                if self.is_valid_phone(clean_phone):
                    return clean_phone
        
        return ""

    def clean_phone_number(self, phone: str) -> str:
        """Clean and format phone number"""
        # Remove all non-digit characters except +
        cleaned = re.sub(r'[^\d+]', '', phone)
        
        # Handle Indian numbers specifically
        if cleaned.startswith('91') and len(cleaned) == 12:
            return '+' + cleaned
        elif cleaned.startswith('0') and len(cleaned) == 11:
            return '+91' + cleaned[1:]
        elif len(cleaned) == 10 and not cleaned.startswith('+'):
            return '+91' + cleaned
        elif cleaned.startswith('+') and len(cleaned) == 13 and cleaned.startswith('+91'):
            return cleaned
        elif len(cleaned) == 12 and cleaned.startswith('91'):
            return '+' + cleaned
        
        return cleaned

    def is_valid_phone(self, phone: str) -> bool:
        """Validate phone number format"""
        if not phone:
            return False
        
        # Remove + for digit counting
        digits_only = phone.replace('+', '')
        
        # Check if it's all digits
        if not digits_only.isdigit():
            return False
        
        # Common valid lengths: 10 (without country code), 11-13 (with country code)
        if len(digits_only) >= 10 and len(digits_only) <= 13:
            return True
        
        return False

    def extract_name(self, text: str) -> str:
        """Simple name extraction"""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Check first 5 non-empty lines
        for line in lines[:5]:
            words = line.split()
            if 2 <= len(words) <= 4:
                # Basic check for name-like pattern
                if (line.istitle() and 
                    not any(char.isdigit() for char in line) and
                    '@' not in line and
                    'http' not in line.lower() and
                    '.com' not in line.lower()):
                    return line
        return "Unknown"

    def extract_skills(self, text: str) -> List[str]:
        """Extract skills using improved keyword matching"""
        # Comprehensive skills list with proper matching
        skills_keywords = {
            'Programming Languages': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c ', 'ruby', 
                'php', 'swift', 'go', 'golang', 'rust', 'kotlin', 'scala', 'r ', 'matlab'
            ],
            'Web Technologies': [
                'html', 'html5', 'css', 'css3', 'react', 'angular', 'vue', 'django', 
                'flask', 'node.js', 'nodejs', 'express', 'spring', 'jquery', 'bootstrap', 
                'tailwind', 'rest api', 'graphql'
            ],
            'Databases': [
                'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite',
                'dynamodb', 'cassandra'
            ],
            'Tools & Platforms': [
                'git', 'github', 'gitlab', 'docker', 'kubernetes', 'jenkins', 'aws',
                'azure', 'gcp', 'linux', 'unix', 'windows', 'jira', 'confluence'
            ],
            'Data Science & AI': [
                'machine learning', 'ml', 'ai', 'data science', 'data analysis',
                'pandas', 'numpy', 'tensorflow', 'pytorch', 'scikit-learn', 'opencv'
            ],
            'Mobile & Cloud': [
                'android', 'ios', 'react native', 'flutter', 'firebase', 'heroku'
            ],
            'Methodologies': [
                'agile', 'scrum', 'devops', 'ci/cd', 'microservices', 'oop'
            ]
        }
        
        found_skills = []
        text_lower = text.lower()
        
        for category, skills in skills_keywords.items():
            for skill in skills:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text_lower):
                    formatted_skill = skill.title() if len(skill) > 2 else skill.upper()
                    if formatted_skill not in found_skills:
                        found_skills.append(formatted_skill)
        
        return found_skills[:15]

    def extract_education(self, text: str) -> List[str]:
        """Extract education information"""
        education_keywords = [
            'university', 'college', 'institute', 'school', 'academy',
            'bachelor', 'master', 'phd', 'degree', 'diploma', 
            'b.sc', 'm.sc', 'b.tech', 'm.tech', 'b.e', 'm.e', 'bs', 'ms',
            'graduat', 'education', 'course', 'certificate'
        ]
        
        lines = text.split('\n')
        education = []
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in education_keywords):
                clean_line = ' '.join(line.split())
                if 10 < len(clean_line) < 200 and clean_line not in education:
                    education.append(clean_line)
        
        return education[:3]

    def extract_experience(self, text: str) -> str:
        """Extract experience summary"""
        # Look for experience section
        lines = text.split('\n')
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in 
                  ['experience', 'work history', 'employment', 'professional', 'career']):
                # Get next few lines as experience context
                exp_lines = []
                for j in range(i+1, min(i+6, len(lines))):
                    if lines[j].strip() and len(lines[j].strip()) > 10:
                        exp_lines.append(lines[j].strip())
                if exp_lines:
                    return ' | '.join(exp_lines[:3])
        
        # Fallback: look for summary or objective section
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in 
                  ['summary', 'objective', 'about', 'profile']):
                exp_lines = []
                for j in range(i+1, min(i+4, len(lines))):
                    if lines[j].strip():
                        exp_lines.append(lines[j].strip())
                if exp_lines:
                    return ' | '.join(exp_lines)
        
        return "Experience details extracted from resume"

    def parse_resume(self, file_path: str, filename: str) -> Dict:
        """Main method to parse resume"""
        # Extract text based on file type
        if filename.lower().endswith('.pdf'):
            text = self.extract_text_from_pdf(file_path)
        elif filename.lower().endswith(('.docx', '.doc')):
            text = self.extract_text_from_docx(file_path)
        else:
            raise ValueError("Unsupported file format. Please upload PDF or DOCX.")
        
        if not text.strip():
            raise ValueError("No text could be extracted from the file.")

        # Extract all information
        parsed_data = {
            'filename': filename,
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'skills': self.extract_skills(text),
            'education': self.extract_education(text),
            'experience': self.extract_experience(text)
        }
        
        # Debug output
        print(f"📞 Extracted phone: '{parsed_data['phone']}'")
        print(f"🛠️ Extracted skills: {parsed_data['skills']}")
        
        return parsed_data