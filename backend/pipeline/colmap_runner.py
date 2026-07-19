import os
import subprocess

# Path to the COLMAP executable. COLMAP is a large (~300 MB) native binary and
# is NOT committed to the repository, so each machine points at its own copy.
# Set the COLMAP_PATH environment variable (see backend/.env.example); the
# default below assumes COLMAP/ sits next to the project root.
_DEFAULT_COLMAP = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "COLMAP",
    "COLMAP.bat",
)

COLMAP_PATH = os.environ.get("COLMAP_PATH", _DEFAULT_COLMAP)


def run_command(command):
    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    if result.returncode != 0:
        raise Exception(result.stderr)

    return result.stdout


def run_colmap(image_dir, sparse_dir):
    os.makedirs(sparse_dir, exist_ok=True)

    database_path = os.path.join(sparse_dir, "database.db")

    run_command([
        COLMAP_PATH,
        "feature_extractor",
        "--database_path", database_path,
        "--image_path", image_dir,
        "--ImageReader.single_camera", "1"
    ])

    run_command([
        COLMAP_PATH,
        "exhaustive_matcher",
        "--database_path", database_path
    ])

    run_command([
        COLMAP_PATH,
        "mapper",
        "--database_path", database_path,
        "--image_path", image_dir,
        "--output_path", sparse_dir
    ])

    model_path = os.path.join(sparse_dir, "0")

    if not os.path.exists(model_path):
        raise Exception("COLMAP failed. sparse/0 was not created.")

    txt_model_path = os.path.join(sparse_dir, "txt")
    os.makedirs(txt_model_path, exist_ok=True)

    run_command([
        COLMAP_PATH,
        "model_converter",
        "--input_path", model_path,
        "--output_path", txt_model_path,
        "--output_type", "TXT"
    ])

    return txt_model_path