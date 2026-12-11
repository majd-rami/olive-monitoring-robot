from pathlib import Path

dataset = Path("olive_dataset")

extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

total_files = 0
total_bytes = 0

print("\nDATASET INFORMATION\n")

for split in ["train", "val", "test"]:
    split_path = dataset / split

    if not split_path.exists():
        continue

    print(f"{split.upper()}:")

    split_total = 0

    for class_folder in sorted(split_path.iterdir()):
        if class_folder.is_dir():
            images = [
                f for f in class_folder.rglob("*")
                if f.suffix.lower() in extensions
            ]

            count = len(images)
            split_total += count
            total_files += count

            for image in images:
                total_bytes += image.stat().st_size

            print(f"  {class_folder.name}: {count} images")

    print(f"  Total {split}: {split_total} images\n")

print(f"TOTAL IMAGES: {total_files}")
print(f"DATASET SIZE: {total_bytes / (1024 * 1024):.2f} MB")