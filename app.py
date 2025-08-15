from flask import Flask, request, render_template_string, send_file
from PyPDF2 import PdfReader
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

app = Flask(__name__)

# Global variable to store extracted PDF data
extracted_pdf_data = None

@app.route('/favicon.ico')
def favicon():
    return '', 204

HTML_TEMPLATE = '''
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF Keyword Extractor Pro</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        :root {
            --primary: #6366f1;
            --secondary: #10b981;
            --danger: #ef4444;
            --text-primary: #1e293b;
            --text-secondary: #64748b;
            --light: #f8fafc;
            --border: #e2e8f0;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            box-shadow: 0 25px 50px rgba(0, 0, 0, 0.1);
            padding: 40px;
            width: 100%;
            max-width: 600px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .header {
            text-align: center;
            margin-bottom: 40px;
        }

        .logo {
            width: 80px;
            height: 80px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 20px;
            box-shadow: 0 8px 32px rgba(99, 102, 241, 0.3);
        }

        .logo i {
            font-size: 36px;
            color: white;
        }

        h1 {
            color: var(--text-primary);
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 10px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .subtitle {
            color: var(--text-secondary);
            font-size: 1.1rem;
            font-weight: 400;
        }

        .upload-section {
            margin-bottom: 30px;
        }

        .file-upload {
            border: 2px dashed var(--border);
            border-radius: 16px;
            padding: 40px 20px;
            text-align: center;
            transition: all 0.3s ease;
            background: var(--light);
            position: relative;
            overflow: hidden;
        }

        .file-upload:hover {
            border-color: var(--primary);
            background: rgba(99, 102, 241, 0.05);
            transform: translateY(-2px);
        }

        .file-upload.dragover {
            border-color: var(--primary);
            background: rgba(99, 102, 241, 0.1);
            transform: scale(1.02);
        }

        .upload-icon {
            font-size: 48px;
            color: var(--primary);
            margin-bottom: 16px;
        }

        .upload-text {
            color: var(--text-secondary);
            font-size: 1rem;
            margin-bottom: 16px;
        }

        .upload-hint {
            color: var(--text-secondary);
            font-size: 0.875rem;
            opacity: 0.7;
        }

        input[type="file"] {
            position: absolute;
            left: -9999px;
            opacity: 0;
        }

        .file-input-label {
            display: inline-block;
            padding: 12px 24px;
            background: var(--primary);
            color: white;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: 500;
            border: none;
            box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
        }

        .file-input-label:hover {
            background: #5145e6;
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
        }

        .keyword-section {
            margin-bottom: 30px;
        }

        label {
            display: block;
            color: var(--text-primary);
            font-weight: 600;
            margin-bottom: 8px;
            font-size: 0.95rem;
        }

        input[type="text"] {
            width: 100%;
            padding: 16px 20px;
            border: 2px solid var(--border);
            border-radius: 12px;
            font-size: 1rem;
            transition: all 0.3s ease;
            background: white;
            color: var(--text-primary);
        }

        input[type="text"]:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
        }

        .submit-btn {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3);
            position: relative;
            overflow: hidden;
        }

        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(99, 102, 241, 0.4);
        }

        .submit-btn:active {
            transform: translateY(0);
        }

        .submit-btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.5s;
        }

        .submit-btn:hover::before {
            left: 100%;
        }

        .result-section {
            margin-top: 30px;
            padding: 24px;
            background: var(--light);
            border-radius: 16px;
            border: 1px solid var(--border);
        }

        .result-header {
            display: flex;
            align-items: center;
            margin-bottom: 16px;
        }

        .result-icon {
            width: 40px;
            height: 40px;
            background: var(--secondary);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 12px;
        }

        .result-icon i {
            color: white;
            font-size: 18px;
        }

        .result-title {
            color: var(--text-primary);
            font-weight: 600;
            font-size: 1.1rem;
        }

        .result-content {
            background: white;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid var(--border);
            max-height: 400px;
            overflow-y: auto;
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            font-size: 0.9rem;
            line-height: 1.6;
            color: var(--text-primary);
        }

        .download-btn {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 12px 24px;
            background: var(--secondary);
            color: white;
            text-decoration: none;
            border-radius: 10px;
            font-weight: 500;
            transition: all 0.3s ease;
            margin-top: 16px;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
        }

        .download-btn:hover {
            background: #059669;
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
        }

        .footer {
            text-align: center;
            margin-top: 40px;
            padding-top: 24px;
            border-top: 1px solid var(--border);
            color: var(--text-secondary);
            font-size: 0.875rem;
        }

        @media (max-width: 640px) {
            .container {
                padding: 24px;
                margin: 10px;
            }

            h1 {
                font-size: 2rem;
            }

            .logo {
                width: 60px;
                height: 60px;
            }

            .logo i {
                font-size: 28px;
            }
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }

        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid var(--border);
            border-top: 4px solid var(--primary);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 16px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">
                <i class="fas fa-file-pdf"></i>
            </div>
            <h1>PDF Keyword Extractor Pro</h1>
            <p class="subtitle">Extract and filter content from PDF documents with ease</p>
        </div>

        <form method="post" enctype="multipart/form-data" id="extractForm">
            <div class="upload-section">
                <div class="file-upload" id="fileUpload">
                    <div class="upload-icon">
                        <i class="fas fa-cloud-upload-alt"></i>
                    </div>
                    <div class="upload-text">
                        <strong>Choose a PDF file</strong> or drag it here
                    </div>
                    <label for="file" class="file-input-label">
                        <i class="fas fa-folder-open"></i> Browse Files
                    </label>
                    <input type="file" id="file" name="file" accept=".pdf" required>
                    <div class="upload-hint">Maximum file size: 10MB</div>
                </div>
            </div>

            <div class="keyword-section">
                <label for="keyword">
                    <i class="fas fa-search"></i> Keywords to Extract (comma-separated)
                </label>
                <input type="text" id="keyword" name="keyword" 
                       placeholder="e.g., python, data science, machine learning" required>
            </div>

            <button type="submit" class="submit-btn">
                <i class="fas fa-magic"></i> Extract Keywords
            </button>
        </form>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Processing your PDF file...</p>
        </div>

        {% if result %}
        <div class="result-section">
            <div class="result-header">
                <div class="result-icon">
                    <i class="fas fa-check-circle"></i>
                </div>
                <div class="result-title">Extraction Results</div>
            </div>
            <div class="result-content">{{ result }}</div>
            <a href="/download" class="download-btn">
                <i class="fas fa-download"></i>
                Download as PDF
            </a>
        </div>
        {% endif %}

        <div class="footer">
            <p>
                <i class="fas fa-shield-alt"></i>
                Your files are processed securely and not stored on our servers
            </p>
        </div>
    </div>

    <script>
        document.getElementById('extractForm').addEventListener('submit', function() {
            document.getElementById('loading').style.display = 'block';
        });

        // Drag and drop functionality
        const fileUpload = document.getElementById('fileUpload');
        const fileInput = document.getElementById('file');

        fileUpload.addEventListener('dragover', function(e) {
            e.preventDefault();
            this.classList.add('dragover');
        });

        fileUpload.addEventListener('dragleave', function(e) {
            e.preventDefault();
            this.classList.remove('dragover');
        });

        fileUpload.addEventListener('drop', function(e) {
            e.preventDefault();
            this.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0 && files[0].type === 'application/pdf') {
                fileInput.files = files;
                updateFileName(files[0].name);
            }
        });

        fileInput.addEventListener('change', function() {
            if (this.files.length > 0) {
                updateFileName(this.files[0].name);
            }
        });

        function updateFileName(name) {
            const uploadText = document.querySelector('.upload-text');
            uploadText.innerHTML = `<strong>Selected:</strong> ${name}`;
        }
    </script>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['file']
        keyword = request.form['keyword']
        
        if file and keyword:
            try:
                # Read PDF content
                pdf_reader = PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                
                # Extract sentences containing keywords
                keywords = [k.strip().lower() for k in keyword.split(',')]
                sentences = text.split('.')
                
                result = []
                for sentence in sentences:
                    sentence = sentence.strip()
                    if any(kw in sentence.lower() for kw in keywords):
                        result.append(sentence)
                
                result_text = '\n\n'.join(result) if result else 'No matching content found.'
                
                # Create PDF for download
                create_pdf(result_text)
                
                return render_template_string(HTML_TEMPLATE, result=result_text)
            except Exception as e:
                return render_template_string(HTML_TEMPLATE, result=f'Error processing file: {str(e)}')
    
    return render_template_string(HTML_TEMPLATE)

def create_pdf(content):
    global extracted_pdf_data
    
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Add content to PDF
    y = 750
    for line in content.split('\n'):
        if y < 50:  # Start new page if needed
            c.showPage()
            y = 750
        c.drawString(50, y, line[:80])  # Limit line length
        y -= 20
    
    c.save()
    buffer.seek(0)
    extracted_pdf_data = buffer

@app.route('/download')
def download():
    global extracted_pdf_data
    if extracted_pdf_data:
        return send_file(extracted_pdf_data, as_attachment=True, download_name='extracted_content.pdf', mimetype='application/pdf')
    return "No file to download.", 404

if __name__ == '__main__':
    print("Starting Flask app...")
    app.run(debug=True, host='127.0.0.1', port=5000)
