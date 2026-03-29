from flask import Flask, request
import os
from waitress import serve

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024 * 1024 # 10GB limit for 4K videos
UPLOAD_DIR = "iphone_sync"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return "Missing file", 400
    
    file = request.files['file']
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # Save the file exactly as it is (HEIC, MOV, etc.)
    file.save(save_path)
    print(f"✅ [RECEIVED] {file.filename}")
    return "OK", 200

if __name__ == '__main__':
    print("🚀 PC Server is LIVE. Ready for 1,428 files.")
    serve(app, host='0.0.0.0', port=5000, threads=1) # Single thread for stability



