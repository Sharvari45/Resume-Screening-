import PyPDF2
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def extract_text(file_path):
    """Extracts text from PDF or TXT files."""
    text = ""
    if file_path.endswith('.pdf'):
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                content = page.extract_text()
                if content: text += content
    else:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    return text

def get_keywords(text):
    """Extracts unique words longer than 2 chars, excluding common stop words."""
    words = re.findall(r'\b\w{3,}\b', text.lower())
    stop_words = {'the', 'and', 'for', 'with', 'from', 'this', 'that', 'you', 'all', 'are', 'was'}
    return set(w for w in words if w not in stop_words)

def rank_resumes(job_desc, resumes_content):
    """Returns scores and missing skills for each resume."""
    all_docs = [job_desc] + resumes_content
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(all_docs)
    
    # Calculate similarity
    scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    
    job_keywords = get_keywords(job_desc)
    results_data = []
    
    for i, content in enumerate(resumes_content):
        resume_keywords = get_keywords(content)
        missing = list(job_keywords - resume_keywords)
        results_data.append({
            'score': round(float(scores[i]) * 100, 2),
            'missing': missing[:8]
        })
    
    return results_data