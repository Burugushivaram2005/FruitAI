
import os
import random
import shutil
from pathlib import Path

SOURCE_DIR = Path("training/dataset/Fruits Original")
OUTPUT_DIR = Path("training/dataset/processed")

random.seed(42)

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

for fruit_dir in SOURCE_DIR.iterdir():
    if not fruit_dir.is_dir():
        continue

    for condition_dir in fruit_dir.iterdir():
        if not condition_dir.is_dir():
            continue

        class_name = f"{fruit_dir.name}_{condition_dir.name}"
        images = [
            file for file in condition_dir.rglob("*")
            if file.is_file()
            and file.suffix.lower() in IMAGE_EXTENSIONS
        ]

        random.shuffle(images)

        total = len(images)
        train_end = int(total * 0.70)
        val_end = train_end + int(total * 0.15)

        splits = {
            "train": images[:train_end],
            "validation": images[train_end:val_end],
            "test": images[val_end:]
        }

        for split, files in splits.items():
            destination = OUTPUT_DIR / split / class_name
            destination.mkdir(parents=True, exist_ok=True)

            for index, image_path in enumerate(files):
                new_name = f"{index}_{image_path.name}"
                shutil.copy2(
                    image_path,
                    destination / new_name
                )

        print(f"{class_name}: {total} images processed")

print("\nDataset preparation completed!")
