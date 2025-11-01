from flask import Flask, render_template, request, jsonify, send_file
import json
import string
import random
from io import BytesIO

app = Flask(__name__)

ALPHABET_LOWER = list(string.ascii_lowercase)
ALPHABET_UPPER = list(string.ascii_uppercase)

def generate_key():
    shuffled = ALPHABET_LOWER.copy()
    random.shuffle(shuffled)
    key = {a: b for a, b in zip(ALPHABET_LOWER, shuffled)}
    # also include uppercase mapping
    key.update({a.upper(): b.upper() for a, b in key.items()})
    return key

def encrypt_text(text, key):
    return ''.join(key.get(ch, ch) for ch in text)

def invert_key(key):
    inv = {v:k for k,v in key.items()}
    return inv

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate_key', methods=['POST'])
def api_generate_key():
    key = generate_key()
    return jsonify(key)

@app.route('/encrypt', methods=['POST'])
def api_encrypt():
    data = request.json or {}
    text = data.get('text', '')
    key = data.get('key')
    if not key:
        return jsonify({'error': 'Key missing'}), 400
    # key is expected to be dict
    try:
        result = encrypt_text(text, key)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({'output': result})

@app.route('/decrypt', methods=['POST'])
def api_decrypt():
    data = request.json or {}
    text = data.get('text', '')
    key = data.get('key')
    if not key:
        return jsonify({'error': 'Key missing'}), 400
    inv = invert_key(key)
    try:
        result = encrypt_text(text, inv)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({'output': result})

@app.route('/export_key', methods=['POST'])
def api_export_key():
    data = request.json or {}
    key = data.get('key')
    if not key:
        return jsonify({'error': 'Key missing'}), 400
    content = json.dumps(key, indent=2)
    b = BytesIO()
    b.write(content.encode('utf-8'))
    b.seek(0)
    return send_file(b, mimetype='application/json', as_attachment=True, download_name='substitution_key.json')

if __name__ == '__main__':
    app.run(debug=True)
