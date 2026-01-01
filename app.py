import os
from flask import Flask, render_template, request
from utils import extract_text, rank_resumes # Import from your new file

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        job_desc = request.form.get('job_description')
        files = request.files.getlist('resumes')
        
        resumes_content = []
        filenames = []

        for file in files:
            path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(path)
            content = extract_text(path)
            resumes_content.append(content)
            filenames.append(file.filename)

        # Call the logic from utils.py
        analysis_results = rank_resumes(job_desc, resumes_content)
        
        # Combine filename with its analysis result
        final_data = []
        for i in range(len(filenames)):
            item = analysis_results[i]
            item['filename'] = filenames[i]
            final_data.append(item)

        final_data = sorted(final_data, key=lambda x: x['score'], reverse=True)
        return render_template('results.html', results=final_data)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)