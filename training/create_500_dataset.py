
from pathlib import Path
import random
import shutil

SOURCE = Path("training/dataset/processed_200")
DESTINATION = Path("training/dataset/processed_500")

random.seed(42)

if DESTINATION.exists():
    raise FileExistsError(
        f"{DESTINATION} already exists. "
        "Please inspect it before running this script again."
    )

splits = {
    "train": 23,
    "validation": 5,
    "test": 5
}

categories = sorted(
    folder.name
    for folder in (SOURCE / "train").iterdir()
    if folder.is_dir()
)

if len(categories) != 15:
    raise ValueError(f"Expected 15 categories, found {len(categories)}")

extra_categories = set(categories[:5])

for split, base_count in splits.items():
    for category in categories:
        source_folder = SOURCE / split / category
        destination_folder = DESTINATION / split / category

        destination_folder.mkdir(parents=True, exist_ok=True)

        files = [
            f for f in source_folder.iterdir()
            if f.is_file()
        ]

        required = base_count

        if split == "train" and category in extra_categories:
            required += 1

        if len(files) < required:
            raise ValueError(
                f"Not enough images in {source_folder}"
            )

        selected = random.sample(files, required)

        for file in selected:
            shutil.copy2(file, destination_folder / file.name)

print("\n500-image dataset created successfully!")

for split in splits:
    total = 0
    print(f"\n--- {split.upper()} ---")

    for category in categories:
        folder = DESTINATION / split / category
        count = len([f for f in folder.iterdir() if f.is_file()])
        total += count
        print(f"{category}: {count}")

    print(f"Total {split}: {total}")

print("\nTOTAL IMAGES: 500")
