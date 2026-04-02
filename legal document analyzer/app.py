from flask import Flask, render_template, request
import os
import re

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Home page
@app.route('/')
def home():
    return render_template('index.html')

# Analyze uploaded legal file
@app.route('/analyze', methods=['POST'])
def analyze():
    if 'document' not in request.files:
        return "No file uploaded"

    file = request.files['document']

    if file.filename == '':
        return "No selected file"

    file_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(file_path)

    # Read uploaded text file
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # ---------------------------
    # ENTITY EXTRACTION
    # ---------------------------
    case_number = re.findall(
        r'(Writ Petition No\.?\s*\d+/\d+|Criminal Appeal No\.?\s*\d+/\d+|Civil Appeal No\.?\s*\d+/\d+)',
        text
    )

    sections = re.findall(
        r'(Section\s+\d+[A-Za-z\-]*|Article\s+\d+|IPC\s+\d+|CrPC\s+\d+)',
        text
    )

    dates = re.findall(
        r'\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b',
        text
    )

    courts = re.findall(
        r'(Supreme Court of India|High Court of [A-Za-z ]+|District Court of [A-Za-z ]+)',
        text
    )

    judges = re.findall(
        r'(Justice\s+[A-Z][a-zA-Z. ]+)',
        text
    )

    # ---------------------------
    # CLAUSE EXTRACTION
    # ---------------------------
    lines = [line.strip() for line in text.split('.') if line.strip()]
    clauses = []

    for line in lines:
        lower_line = line.lower()

        if "facts of the case" in lower_line or "brief facts" in lower_line:
            label = "FACTS"
        elif "argued" in lower_line or "counsel submitted" in lower_line or "petitioner argued" in lower_line:
            label = "ARGUMENTS"
        elif "issue for consideration" in lower_line or "question for determination" in lower_line:
            label = "ISSUE"
        elif "court held" in lower_line or "it is held" in lower_line:
            label = "JUDGMENT"
        elif "petition is allowed" in lower_line or "petition is dismissed" in lower_line:
            label = "ORDER"
        else:
            label = "OTHER"

        clauses.append((line, label))

    return render_template(
        'index.html',
        text=text,
        case_number=case_number,
        sections=sections,
        dates=dates,
        courts=courts,
        judges=judges,
        clauses=clauses
    )

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)