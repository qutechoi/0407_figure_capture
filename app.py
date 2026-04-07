import os
import uuid
import shutil
import zipfile
import io

from flask import Flask, request, render_template, send_file, jsonify, url_for
import fitz  # PyMuPDF
from PIL import Image

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
EXTRACT_DIR = os.path.join(os.path.dirname(__file__), "extracted")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(EXTRACT_DIR, exist_ok=True)


def extract_figures(pdf_path: str, job_id: str) -> list[dict]:
    """Extract images/figures from a PDF and save them as PNG files."""
    out_dir = os.path.join(EXTRACT_DIR, job_id)
    os.makedirs(out_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    figures: list[dict] = []
    img_index = 0

    for page_num in range(len(doc)):
        page = doc[page_num]
        image_list = page.get_images(full=True)

        for img_info in image_list:
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
            except Exception:
                continue

            image_bytes = base_image["image"]
            ext = base_image["ext"]
            width = base_image["width"]
            height = base_image["height"]

            # Skip tiny images (icons, bullets, etc.)
            if width < 50 or height < 50:
                continue

            img_index += 1
            filename = f"page{page_num + 1}_fig{img_index}.png"
            filepath = os.path.join(out_dir, filename)

            # Convert to PNG via Pillow for consistency
            try:
                img = Image.open(io.BytesIO(image_bytes))
                img.save(filepath, "PNG")
            except Exception:
                # Fallback: save raw bytes with original extension
                fallback_name = f"page{page_num + 1}_fig{img_index}.{ext}"
                filepath = os.path.join(out_dir, fallback_name)
                filename = fallback_name
                with open(filepath, "wb") as f:
                    f.write(image_bytes)

            figures.append({
                "filename": filename,
                "page": page_num + 1,
                "width": width,
                "height": height,
                "url": url_for("get_image", job_id=job_id, filename=filename),
            })

    doc.close()
    return figures


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "pdf" not in request.files:
        return jsonify({"error": "No PDF file provided"}), 400

    file = request.files["pdf"]
    if file.filename == "" or not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Please upload a valid PDF file"}), 400

    job_id = uuid.uuid4().hex[:12]
    pdf_path = os.path.join(UPLOAD_DIR, f"{job_id}.pdf")
    file.save(pdf_path)

    try:
        figures = extract_figures(pdf_path, job_id)
    except Exception as e:
        return jsonify({"error": f"Failed to process PDF: {e}"}), 500
    finally:
        # Clean up uploaded PDF
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

    return jsonify({"job_id": job_id, "figures": figures, "count": len(figures)})


@app.route("/images/<job_id>/<filename>")
def get_image(job_id, filename):
    filepath = os.path.join(EXTRACT_DIR, job_id, filename)
    if not os.path.isfile(filepath):
        return jsonify({"error": "Image not found"}), 404
    return send_file(filepath)


@app.route("/download/<job_id>")
def download_all(job_id):
    job_dir = os.path.join(EXTRACT_DIR, job_id)
    if not os.path.isdir(job_dir):
        return jsonify({"error": "Job not found"}), 404

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname in os.listdir(job_dir):
            zf.write(os.path.join(job_dir, fname), fname)
    buf.seek(0)

    return send_file(buf, mimetype="application/zip",
                     as_attachment=True, download_name=f"figures_{job_id}.zip")


@app.route("/cleanup/<job_id>", methods=["DELETE"])
def cleanup(job_id):
    job_dir = os.path.join(EXTRACT_DIR, job_id)
    if os.path.isdir(job_dir):
        shutil.rmtree(job_dir)
    return jsonify({"status": "cleaned"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
