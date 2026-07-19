import os
import cv2


def resize_frame(frame, max_width=1280):
    height, width = frame.shape[:2]

    if width <= max_width:
        return frame

    scale = max_width / width
    new_width = int(width * scale)
    new_height = int(height * scale)

    resized = cv2.resize(
        frame,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA
    )

    return resized


def extract_frames(video_path, image_dir, fps=2, max_width=1280, jpg_quality=90):
    os.makedirs(image_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise Exception("Could not open video")

    video_fps = cap.get(cv2.CAP_PROP_FPS)

    if video_fps <= 0:
        video_fps = 30

    interval = max(1, int(video_fps / fps))

    frame_index = 0
    saved_count = 0

    while True:
        success, frame = cap.read()

        if not success:
            break

        if frame_index % interval == 0:
            frame = resize_frame(frame, max_width=max_width)

            frame_path = os.path.join(
                image_dir,
                f"frame_{saved_count:05d}.jpg"
            )

            cv2.imwrite(
                frame_path,
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, jpg_quality]
            )

            saved_count += 1

        frame_index += 1

    cap.release()

    return saved_count