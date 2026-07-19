import os
import requests
import sqlite3
from uuid import uuid4
from flask import Flask, jsonify, request
from flask_cors import CORS

from pipeline.frame_extractor import extract_frames
from pipeline.colmap_runner import run_colmap
from pipeline.transform_generator import generate_transforms_json
from pipeline.package_builder import create_package

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
PROCESSED_DIR = os.path.join(BASE_DIR, "processed")
PACKAGES_DIR = os.path.join(BASE_DIR, "packages")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
DB_PATH = os.path.join(BASE_DIR, "projects.db")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(PACKAGES_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT UNIQUE,
            video_path TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()

def download_video_from_url(video_url, project_id):
    project_upload_dir = os.path.join(UPLOAD_DIR, project_id)
    os.makedirs(project_upload_dir, exist_ok=True)

    video_path = os.path.join(project_upload_dir, "input_video.mp4")

    response = requests.get(video_url, stream=True)

    if response.status_code != 200:
        raise Exception("Could not download video from Cloudinary")

    with open(video_path, "wb") as file:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                file.write(chunk)

    return video_path

@app.route("/")
def home():
    return jsonify({"message": "Backend working"})


@app.route("/upload", methods=["POST"])
def upload_video():
    if "video" not in request.files:
        return jsonify({"error": "No video file received"}), 400

    video = request.files["video"]

    if video.filename == "":
        return jsonify({"error": "No selected file"}), 400

    project_id = str(uuid4())

    project_upload_dir = os.path.join(UPLOAD_DIR, project_id)
    os.makedirs(project_upload_dir, exist_ok=True)

    video_path = os.path.join(project_upload_dir, video.filename)
    video.save(video_path)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO projects (project_id, video_path, status) VALUES (?, ?, ?)",
        (project_id, video_path, "uploaded")
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Video uploaded successfully",
        "project_id": project_id,
        "status": "uploaded"
    })


@app.route("/admin/projects", methods=["GET"])
def get_projects():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT project_id, video_path, status FROM projects ORDER BY id DESC")
    rows = cur.fetchall()

    conn.close()

    projects = []

    for row in rows:
        projects.append({
            "project_id": row[0],
            "video_path": row[1],
            "status": row[2]
        })

    return jsonify(projects)

@app.route("/download-test", methods=["POST"])
def download_test():
    data = request.get_json()

    if not data or "video_url" not in data:
        return jsonify({"error": "video_url is required"}), 400

    project_id = str(uuid4())

    try:
        video_path = download_video_from_url(
            data["video_url"],
            project_id
        )

        return jsonify({
            "message": "Video downloaded successfully",
            "project_id": project_id,
            "video_path": video_path
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/process-video", methods=["POST"])
def process_video():

    data = request.get_json()

    if not data or "video_url" not in data:
        return jsonify({"error": "video_url required"}), 400

    project_id = str(uuid4())

    try:
        # Download
        video_path = download_video_from_url(
            data["video_url"],
            project_id
        )

        # Create folders
        project_dir = os.path.join(PROCESSED_DIR, project_id)

        image_dir = os.path.join(
            project_dir,
            "images"
        )

        sparse_dir = os.path.join(
            project_dir,
            "sparse"
        )

        os.makedirs(image_dir, exist_ok=True)
        os.makedirs(sparse_dir, exist_ok=True)

        # Extract frames
        frame_count = extract_frames(
            video_path,
            image_dir,
            fps=3
        )

        # Run COLMAP
        txt_model_path = run_colmap(
            image_dir,
            sparse_dir
        )

        # Generate transforms.json
        transforms_path = os.path.join(
            project_dir,
            "transforms.json"
        )

        generate_transforms_json(
            txt_model_path,
            transforms_path
        )

        # Create ZIP package
        package_path = create_package(
            project_id,
            image_dir,
            transforms_path,
            PACKAGES_DIR
        )

        return jsonify({
            "message": "Processing completed",
            "project_id": project_id,
            "frames": frame_count,
            "transforms_json": transforms_path,
            "package": package_path
        })

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="127.0.0.1", port=port, debug=debug)