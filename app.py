from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
import time
import threading
import os
import uuid
import subprocess
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'vortex-3d-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

UPLOAD_FOLDER = 'uploads'
WORDLIST_FOLDER = os.path.expanduser("~/Wordlists")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(WORDLIST_FOLDER, exist_ok=True)

crack_history = []

def crack_hash_background(target_hash, wordlist_path, hash_type, is_temp_wordlist):
    start_time = time.time()
    
    # --- PDF CRACKING ---
    if target_hash.startswith("$pdf$"):
        socketio.emit('progress', {'attempts': 0, 'speed': 0, 'current_word': 'Running John the Ripper...'})
        hash_file = f"temp_{uuid.uuid4()}.hash"
        with open(hash_file, 'w') as f: f.write(target_hash)
        
        try:
            subprocess.run(['john', '--format=pdf', f'--wordlist={wordlist_path}', hash_file], capture_output=True, text=True, timeout=300)
            show_result = subprocess.run(['john', '--show', hash_file], capture_output=True, text=True)
            
            output = show_result.stdout.strip()
            if output and '0 password hashes cracked' not in output and 'password hashes cracked' not in output:
                first_line = output.splitlines()[0]
                # John's output format: "filename:password"
                if ':' in first_line:
                    password = first_line.split(':', 1)[1].strip()
                    result = {
                        'password': password,
                        'attempts': 1,
                        'time_taken': round(time.time() - start_time, 2),
                        'hash_type': 'PDF',
                        'hash': target_hash
                    }
                    crack_history.append(result)
                    socketio.emit('cracked', result)
                else:
                    socketio.emit('failed', {'attempts': 1})
            else:
                socketio.emit('failed', {'attempts': 1})
        except Exception as e:
            socketio.emit('error', {'message': str(e)})
        
        if os.path.exists(hash_file): os.remove(hash_file)
        if is_temp_wordlist and os.path.exists(wordlist_path): os.remove(wordlist_path)
        return

    # --- STANDARD HASH CRACKING (Hashcat) ---
    hashcat_mode = "0"
    if hash_type == "sha1": hashcat_mode = "100"
    elif hash_type == "sha256": hashcat_mode = "1400"

    hash_file = f"temp_{uuid.uuid4()}.hash"
    with open(hash_file, 'w') as f: f.write(target_hash)

    try:
        socketio.emit('progress', {'attempts': 0, 'speed': 0, 'current_word': 'Initializing Hashcat GPU engine...'})
        cmd = ['hashcat', '-m', hashcat_mode, target_hash, wordlist_path, '--force', '--potfile-disable', '--quiet']
        subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        
        show_cmd = ['hashcat', '-m', hashcat_mode, target_hash, '--show', '--potfile-disable', '--quiet']
        show_result = subprocess.run(show_cmd, capture_output=True, text=True)
        
        output = show_result.stdout.strip()
        if output:
            first_line = output.splitlines()[0]
            # Hashcat output format: "hash:password"
            if ':' in first_line:
                # Split from the LEFT; the hash can contain colons but password is after the last colon?
                # For standard hashes (MD5/SHA1/SHA256), the hash has NO colons.
                # Format is exactly hash:password
                password = first_line.split(':', 1)[1].strip()
                
                result = {
                    'password': password,
                    'attempts': 0,
                    'time_taken': round(time.time() - start_time, 2),
                    'hash_type': hash_type,
                    'hash': target_hash
                }
                crack_history.append(result)
                socketio.emit('cracked', result)
            else:
                socketio.emit('failed', {'attempts': 0})
        else:
            socketio.emit('failed', {'attempts': 0})
    except Exception as e:
        socketio.emit('error', {'message': f'Hashcat Error: {str(e)}'})
    finally:
        if os.path.exists(hash_file): os.remove(hash_file)
        if is_temp_wordlist and os.path.exists(wordlist_path): os.remove(wordlist_path)

def extract_file_hash(filepath, ext):
    ext = ext.lower()
    tools = {
        '.pdf': ('pdf2john', r'(\$pdf\$[^\s]+)'),
        '.zip': ('zip2john', r'(\$pkzip2\$[^\s]+)'),
        '.rar': ('rar2john', r'(\$rar5\$[^\s]+|\$rar\$[^\s]+)'),
        '.docx': ('office2john', r'(\$office\$[^\s]+)'),
        '.xlsx': ('office2john', r'(\$office\$[^\s]+)'),
        '.pptx': ('office2john', r'(\$office\$[^\s]+)')
    }
    
    if ext in tools:
        tool, regex = tools[ext]
        result = subprocess.run([tool, filepath], capture_output=True, text=True)
        output = result.stdout + result.stderr
        match = re.search(regex, output)
        return match.group(1) if match else None
    return None

@app.route('/')
def index(): return render_template('index.html')

@app.route('/api/wordlists')
def api_wordlists():
    try:
        files = [f for f in os.listdir(WORDLIST_FOLDER) if f.endswith('.txt')]
        return jsonify({'wordlists': sorted(files)})
    except Exception as e:
        return jsonify({'wordlists': [], 'error': str(e)})

@app.route('/upload_pdf', methods=['POST'])
def upload_pdf():
    if 'pdf_file' not in request.files: return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['pdf_file']
    ext = os.path.splitext(file.filename)[1].lower()
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    try:
        hash_val = extract_file_hash(filepath, ext)
        os.remove(filepath)
        if not hash_val:
            return jsonify({'error': f'Could not extract hash from {ext} file.'}), 400
        return jsonify({'success': True, 'hash': hash_val, 'file_type': ext})
    except Exception as e:
        if os.path.exists(filepath): os.remove(filepath)
        return jsonify({'error': str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    target_hash = request.form.get('target_hash')
    hash_type = request.form.get('hash_type')
    wordlist_name = request.form.get('wordlist_name')
    
    if not target_hash: return jsonify({'error': 'Missing hash'}), 400

    is_temp_wordlist = False

    if wordlist_name and wordlist_name != 'custom':
        wordlist_path = os.path.join(WORDLIST_FOLDER, wordlist_name)
        if not os.path.exists(wordlist_path):
            return jsonify({'error': f'Wordlist {wordlist_name} not found'}), 400
    else:
        if 'wordlist' not in request.files or request.files['wordlist'].filename == '':
            return jsonify({'error': 'No wordlist provided'}), 400
        file = request.files['wordlist']
        filename = f"{uuid.uuid4()}_{file.filename}"
        wordlist_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(wordlist_path)
        is_temp_wordlist = True

    threading.Thread(target=crack_hash_background, args=(target_hash, wordlist_path, hash_type, is_temp_wordlist)).start()
    return jsonify({'success': True})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5002, debug=False)
