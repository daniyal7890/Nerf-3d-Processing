<div align="center">

# NeRFStudio — AI-Based 3D Reconstruction

**Reconstruct photorealistic 3D scenes from ordinary video using Neural Radiance Fields (NeRF).**

Upload a short video of an object or scene, and the pipeline extracts frames, recovers
camera poses with Structure-from-Motion, and produces a NeRF-ready training package.

<sub>Final Year Project · Neural Radiance Fields · Computer Vision · Full-Stack</sub>

</div>

---

## Overview

NeRFStudio is a full-stack portal that turns a casual video capture into a dataset ready
for neural 3D reconstruction. A user uploads a video through the web interface; the
processing engine then:

1. Extracts evenly-spaced frames from the video (OpenCV).
2. Runs **COLMAP** Structure-from-Motion to recover intrinsic and extrinsic camera parameters.
3. Converts the recovered poses into a NeRF-standard `transforms.json`.
4. Packages the images + poses into a single `.zip` ready to train a NeRF model.

The system is split into a **live web frontend** and a **local processing engine**, because
NeRF preprocessing (COLMAP) is compute-heavy and runs best on a real GPU/CPU rather than
free cloud hosting.

## Architecture

```
                        ┌─────────────────────────────┐
                        │        Web Frontend          │   (GitHub Pages — live)
                        │  index.html / admin.html     │
                        │  Sora UI · vanilla JS         │
                        └──────────────┬──────────────┘
                                       │
              upload video             │  check status
                                       ▼
        ┌────────────────┐     ┌───────────────┐
        │   Cloudinary   │     │    Supabase    │   (managed cloud services)
        │  video storage │     │  job records   │
        └───────┬────────┘     └───────────────┘
                │ video URL
                ▼
        ┌─────────────────────────────────────────┐
        │        Local Processing Engine           │   (your PC — Flask)
        │  ┌───────────┐  ┌────────┐  ┌─────────┐  │
        │  │  Frame    │─▶│ COLMAP │─▶│ transforms│ │
        │  │ extractor │  │  SfM   │  │  .json    │ │
        │  └───────────┘  └────────┘  └─────────┘  │
        │              ▼                            │
        │        NeRF package (.zip)                │
        └─────────────────────────────────────────┘
```

## Tech Stack

| Layer            | Technology                                              |
| ---------------- | ------------------------------------------------------- |
| Frontend         | HTML5, CSS3 (custom design system), vanilla JavaScript (ES modules) |
| Cloud services   | Supabase (job database), Cloudinary (video storage)     |
| Backend / engine | Python, Flask, Flask-CORS                               |
| Computer vision  | OpenCV (frame extraction), COLMAP (Structure-from-Motion), NumPy |
| Output           | NeRF-standard `transforms.json` + image package         |

## Repository Structure

```
public/
├── index.html            # Main portal (upload + status)
├── admin.html            # Admin dashboard (trigger processing)
├── script.js             # Frontend logic (upload / status)
├── admin.js              # Admin dashboard logic
├── config.js             # Frontend configuration (public keys, backend URL)
├── style.css             # Shared styles
├── results/              # Result viewer page
└── backend/
    ├── app.py            # Flask API (upload, process-video, admin)
    ├── requirements.txt  # Python dependencies
    ├── .env.example      # Backend configuration template
    └── pipeline/
        ├── frame_extractor.py     # Video → frames (OpenCV)
        ├── colmap_runner.py       # Runs COLMAP SfM
        ├── transform_generator.py # COLMAP poses → transforms.json
        └── package_builder.py     # Bundles NeRF-ready .zip
```

> Note: `COLMAP/` (the ~300 MB native binary) and generated runtime folders
> (`uploads/`, `processed/`, `packages/`) are intentionally **not** committed — see `.gitignore`.

## Getting Started

### 1. Frontend

The frontend is fully static and is deployed live via **GitHub Pages**. To run it locally:

```bash
# from the project root
python -m http.server 8080
# then open http://localhost:8080
```

Configuration lives in `config.js`. The Supabase and Cloudinary values there are
**public by design** (the Supabase key is a publishable/anon key protected by Row Level
Security, and the Cloudinary preset is an unsigned upload preset). `BACKEND_URL` points at
the local engine and can be changed if you tunnel or host it elsewhere.

### 2. Backend (local processing engine)

The backend requires [COLMAP](https://colmap.github.io/) installed on your machine.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate    # macOS / Linux

pip install -r requirements.txt

# configure paths
copy .env.example .env         # Windows  (cp on macOS/Linux)
# edit .env and set COLMAP_PATH to your COLMAP executable

python app.py                  # serves on http://127.0.0.1:5000
```

Because COLMAP and NeRF preprocessing are compute-heavy, the engine is designed to run on
your own hardware. When the live frontend calls the backend, that machine must be running
`app.py` locally (or exposing it via a tunnel).

## Pipeline in Detail

| Stage | Module | What it does |
| ----- | ------ | ------------ |
| 1. Frame extraction | `frame_extractor.py` | Samples frames at a target FPS, resizes for consistency, writes JPEGs. |
| 2. Structure-from-Motion | `colmap_runner.py` | Runs COLMAP feature extraction → matching → mapping → model conversion to recover camera poses. |
| 3. Pose conversion | `transform_generator.py` | Converts COLMAP quaternion+translation poses into NeRF camera-to-world matrices and computes the camera FOV. |
| 4. Packaging | `package_builder.py` | Zips images + `transforms.json` into a training-ready NeRF package. |

## Screenshots

_Screenshots of the portal and admin dashboard live in [`screenshots/`](./screenshots)._

## Roadmap / Future Work

- In-browser 3D viewer for reconstructed scenes (currently a placeholder in `results/`).
- Job queue + progress streaming instead of synchronous processing.
- Automated NeRF training step after package creation.

## License

Academic / educational project. Add a license file if you intend others to reuse the code.
