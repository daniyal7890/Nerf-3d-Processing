import os
import zipfile


def create_package(project_id, image_dir, transforms_path, packages_dir):
    os.makedirs(packages_dir, exist_ok=True)

    package_path = os.path.join(
        packages_dir,
        f"{project_id}_nerf_package.zip"
    )

    with zipfile.ZipFile(package_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.write(transforms_path, "transforms.json")

        for image_name in os.listdir(image_dir):
            image_path = os.path.join(image_dir, image_name)

            if os.path.isfile(image_path):
                zip_file.write(image_path, f"images/{image_name}")

    return package_path