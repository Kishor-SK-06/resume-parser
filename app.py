from flask import Flask, render_template, request, jsonify
import os
from parser import ResumeParser
from database import Database

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

parser = ResumeParser()
db = Database()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_resume():
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        
        try:
            parsed_data = parser.parse_resume(filepath, file.filename)
            db.insert_resume(parsed_data)
            
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
            
            return jsonify({
                'message': 'Resume parsed successfully!',
                'data': parsed_data
            })
            
        except Exception as e:
            # Clean up file even if parsing fails
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': 'Invalid file type. Please upload PDF or DOCX.'}), 400

@app.route('/resumes')
def get_resumes():
    try:
        resumes = db.get_all_resumes()
        resume_list = []
        
        for resume in resumes:
            # Convert stored strings back to lists for display
            skills = resume[5].split(',') if resume[5] else []
            education = resume[6].split('|') if resume[6] else []
            
            resume_list.append({
                'id': resume[0],
                'filename': resume[1],
                'name': resume[2],
                'email': resume[3],
                'phone': resume[4],
                'skills': skills,
                'education': education,
                'experience': resume[7],
                'created_at': resume[8]
            })
        
        return jsonify(resume_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search')
def search_resumes():
    query = request.args.get('q', '')
    if not query:
        return jsonify({'error': 'No search query provided'}), 400
    
    try:
        resumes = db.get_all_resumes()
        results = []
        
        for resume in resumes:
            skills = resume[5].split(',') if resume[5] else []
            education = resume[6].split('|') if resume[6] else []
            
            # Search in name, skills, education
            search_text = f"{resume[2]} {resume[5]} {resume[6]}".lower()
            if query.lower() in search_text:
                results.append({
                    'id': resume[0],
                    'filename': resume[1],
                    'name': resume[2],
                    'email': resume[3],
                    'phone': resume[4],
                    'skills': skills,
                    'education': education,
                    'experience': resume[7],
                    'created_at': resume[8]
                })
        
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'pdf', 'docx', 'doc'}

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)