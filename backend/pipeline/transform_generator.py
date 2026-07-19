import os
import json
import numpy as np


def qvec_to_rotmat(qvec):
    qw, qx, qy, qz = qvec

    return np.array([
        [1 - 2*qy*qy - 2*qz*qz, 2*qx*qy - 2*qz*qw, 2*qx*qz + 2*qy*qw],
        [2*qx*qy + 2*qz*qw, 1 - 2*qx*qx - 2*qz*qz, 2*qy*qz - 2*qx*qw],
        [2*qx*qz - 2*qy*qw, 2*qy*qz + 2*qx*qw, 1 - 2*qx*qx - 2*qy*qy]
    ])


def read_cameras_txt(cameras_path):
    cameras = {}

    with open(cameras_path, "r") as file:
        for line in file:
            if line.startswith("#") or line.strip() == "":
                continue

            parts = line.strip().split()
            camera_id = int(parts[0])
            width = float(parts[2])
            params = list(map(float, parts[4:]))

            cameras[camera_id] = {
                "width": width,
                "params": params
            }

    return cameras


def generate_transforms_json(txt_model_path, output_json_path):
    cameras_path = os.path.join(txt_model_path, "cameras.txt")
    images_path = os.path.join(txt_model_path, "images.txt")

    cameras = read_cameras_txt(cameras_path)

    first_camera = list(cameras.values())[0]
    width = first_camera["width"]
    focal = first_camera["params"][0]

    camera_angle_x = 2 * np.arctan(width / (2 * focal))

    frames = []

    with open(images_path, "r") as file:
        lines = file.readlines()

    index = 0

    while index < len(lines):
        line = lines[index].strip()

        if line.startswith("#") or line == "":
            index += 1
            continue

        parts = line.split()

        qvec = np.array(list(map(float, parts[1:5])))
        tvec = np.array(list(map(float, parts[5:8]))).reshape(3, 1)
        image_name = parts[9]

        R = qvec_to_rotmat(qvec)

        world_to_camera = np.eye(4)
        world_to_camera[:3, :3] = R
        world_to_camera[:3, 3:] = tvec

        camera_to_world = np.linalg.inv(world_to_camera)

        frames.append({
            "file_path": f"images/{image_name}",
            "transform_matrix": camera_to_world.tolist()
        })

        index += 2

    data = {
        "camera_angle_x": float(camera_angle_x),
        "frames": frames
    }

    with open(output_json_path, "w") as file:
        json.dump(data, file, indent=4)

    return output_json_path