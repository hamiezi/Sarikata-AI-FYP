import os
import uuid
import threading
from flask import Flask, render_template, request, redirect, send_from_directory, jsonify
from werkzeug.utils import secure_filename
from audio_processor import separate_vocals, transcribe_audio
from translator import process_translation
from youtube_handler import download_youtube_audio

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/input'
app.config['OUTPUT_FOLDER'] = 'uploads/output'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

JOBS = {}

def run_ai_pipeline(job_id, input_filepath, filename, base_filename, direction="en_to_ms"):
    """Executes the AI components and updates the job status dictionary."""
    try:
        source_lang = 'ms' if direction == 'ms_to_en' else 'en'
        dir_label = 'Malay → English' if direction == 'ms_to_en' else 'English → Malay'

        JOBS[job_id]['stage'] = '1/3: Separating Vocals (HTDemucs)...'
        vocal_track_path = separate_vocals(input_filepath, app.config['OUTPUT_FOLDER'])

        if not vocal_track_path:
            raise Exception("Vocal separation failed.")

        JOBS[job_id]['stage'] = f'2/3: Transcribing Audio (Whisper Turbo - {source_lang.upper()})...'
        original_vtt = transcribe_audio(vocal_track_path, app.config['OUTPUT_FOLDER'], base_filename, language=source_lang)

        JOBS[job_id]['stage'] = f'3/3: Translating Lyrics ({dir_label})...'
        process_translation(original_vtt, app.config['OUTPUT_FOLDER'], base_filename, direction=direction)

        JOBS[job_id]['status'] = 'complete'
        JOBS[job_id]['result_url'] = f"/player?filename={filename}&base_filename={base_filename}&direction={direction}"

    except Exception as e:
        JOBS[job_id]['status'] = 'error'
        JOBS[job_id]['message'] = str(e)

def run_youtube_pipeline(job_id, youtube_url, direction="en_to_ms"):
    """Downloads YouTube audio before passing it to the main AI pipeline."""
    try:
        JOBS[job_id]['stage'] = 'Downloading Audio (YouTube)...'
        filename, input_filepath = download_youtube_audio(youtube_url, app.config['UPLOAD_FOLDER'])

        if not filename:
            raise Exception("Failed to extract YouTube audio.")

        base_filename = os.path.splitext(filename)[0]
        run_ai_pipeline(job_id, input_filepath, filename, base_filename, direction=direction)

    except Exception as e:
        JOBS[job_id]['status'] = 'error'
        JOBS[job_id]['message'] = str(e)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    direction = request.form.get('direction', 'en_to_ms')

    if file and file.filename != '':
        filename = secure_filename(file.filename)
        base_filename = os.path.splitext(filename)[0]
        input_filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_filepath)

        job_id = str(uuid.uuid4())
        JOBS[job_id] = {'status': 'processing', 'stage': 'Initializing file...'}
        threading.Thread(
            target=run_ai_pipeline,
            args=(job_id, input_filepath, filename, base_filename, direction)
        ).start()

        return jsonify({'job_id': job_id})
    return jsonify({'error': 'Invalid file'}), 400

@app.route('/youtube', methods=['POST'])
def process_youtube():
    youtube_url = request.form.get('youtube_url')
    direction = request.form.get('direction', 'en_to_ms')

    if not youtube_url:
        return jsonify({'error': 'No URL provided'}), 400

    job_id = str(uuid.uuid4())
    JOBS[job_id] = {'status': 'processing', 'stage': 'Initializing download...'}
    threading.Thread(
        target=run_youtube_pipeline,
        args=(job_id, youtube_url, direction)
    ).start()

    return jsonify({'job_id': job_id})

@app.route('/status/<job_id>')
def get_status(job_id):
    job = JOBS.get(job_id)
    if not job:
        return jsonify({'status': 'error', 'message': 'Job not found'}), 404
    return jsonify(job)

@app.route('/player')
def render_player():
    filename = request.args.get('filename')
    base_filename = request.args.get('base_filename')
    direction = request.args.get('direction', 'en_to_ms')

    if not filename or not base_filename:
        return redirect('/')
    return render_template('player.html', filename=filename, base_filename=base_filename, direction=direction)

@app.route('/media/input/<filename>')
def serve_input(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/media/output/<filename>')
def serve_output(filename):
    return send_from_directory(app.config['OUTPUT_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)