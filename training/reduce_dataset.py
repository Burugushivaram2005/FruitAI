
import random
import shutil
from pathlib import Path

SOURCE = Path("training/dataset/processed")
DESTINATION = Path("training/dataset/processed_200")

random.seed(42)

# Keep the same 70/15/15 split
SPLITS = {
    "train": 140,
    "validation": 30,
    "test": 30
}

for split, required_count in SPLITS.items():

    source_split = SOURCE / split
    destination_split = DESTINATION / split

    if not source_split.exists():
        raise FileNotFoundError(f"Missing folder: {source_split}")

    for class_dir in sorted(source_split.iterdir()):

        if not class_dir.is_dir():
            continue

        images = [
            file for file in class_dir.iterdir()
            if file.is_file()
            and file.suffix.lower() in
            {".jpg", ".jpeg", ".png"}
        ]

        if len(images) < required_count:
            raise ValueError(
                f"Not enough images in {class_dir}"
            )

        selected = random.sample(images, required_count)

        output_class = destination_split / class_dir.name
        output_class.mkdir(parents=True, exist_ok=True)

        for image_path in selected:
            shutil.copy2(
                image_path,
                output_class / image_path.name
            )

        print(
            f"{split} | {class_dir.name}: "
            f"{len(selected)} images"
        )

print("\nSmaller dataset created successfully!")
print("Total images: 3000")
print("Original dataset unchanged.")
