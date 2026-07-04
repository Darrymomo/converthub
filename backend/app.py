from flask import send_from_directory
from pdf2docx import Converter
import uuid

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import subprocess

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/api/health")
def health():
    return jsonify({
        "status": "online",
        "project": "ConvertHub"
    })

@app.route("/api/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    return jsonify({
        "message": "File uploaded",
        "filename": file.filename
    })

@app.route("/api/pdf-to-word", methods=["POST"])
def pdf_to_word():

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    input_filename = str(uuid.uuid4()) + ".pdf"
    output_filename = str(uuid.uuid4()) + ".docx"

    input_path = os.path.join(UPLOAD_FOLDER, input_filename)
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    file.save(input_path)

    cv = Converter(input_path)
    cv.convert(output_path)
    cv.close()

    return jsonify({
        "message": "Conversion successful",
        "download_url": "/api/download/" + output_filename
    })
@app.route("/api/word-to-pdf", methods=["POST"])
def word_to_pdf():

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    input_filename = str(uuid.uuid4()) + ".docx"
    input_path = os.path.join(UPLOAD_FOLDER, input_filename)

    file.save(input_path)

    subprocess.run([
        "libreoffice",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        OUTPUT_FOLDER,
        input_path
    ], check=True)

    output_filename = input_filename.replace(".docx", ".pdf")

    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    if not os.path.exists(output_path):
        return jsonify({"error": "PDF conversion failed"}), 500

    return jsonify({
        "message": "Conversion successful",
        "download_url": "/api/download/" + output_filename
    })

@app.route("/api/merge-pdf", methods=["POST"])
def merge_pdf():
    return jsonify({
        "message": "Merge PDF endpoint"
    })

@app.route("/api/compress-pdf", methods=["POST"])
def compress_pdf():
    return jsonify({
        "message": "Compress PDF endpoint"
    })
@app.route("/api/download/<filename>")
def download_file(filename):
    return send_from_directory(
        OUTPUT_FOLDER,
        filename,
        as_attachment=True
    )
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5010)
