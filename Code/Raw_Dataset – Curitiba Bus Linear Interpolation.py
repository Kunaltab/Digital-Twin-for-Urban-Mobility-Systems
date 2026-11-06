from huggingface_hub import snapshot_download
from pathlib import Path
from datetime import datetime
import shutil

# 1. Download dataset from Hugging Face
data_path = Path(
    snapshot_download(
        repo_id="curitibaresearch/bus-linear-interpolation",
        repo_type="dataset"
    )
)
print("Dataset downloaded at:")
print(data_path)


# 2. Find the main project folder
project = Path(__file__).resolve().parents[1]
curitiba = (
    project
    / "Datasets"
    / "CuritibaResearch_Bus-linear-interpolation"
)
categories = [
    "bus_itineraries",
    "bus_tracking",
    "bus_lines"
]
for category in categories:
    (curitiba / category).mkdir(parents=True, exist_ok=True)


# 3. Find all Parquet files
files = list(data_path.rglob("*.parquet"))
print(f"\nTotal Parquet files found: {len(files)}")


# 4. Initialize counters
file_counts = {
    category: 0 for category in categories
}
skipped_count = 0


# 5. Organize dataset files
for file in files:
    relative_path = file.relative_to(data_path)
    parts = relative_path.parts
    category = parts[0]
    if category not in categories:
        skipped_count += 1
        continue
    destination_root = curitiba / category
    # Extract date partitions where available
    if (
        len(parts) >= 5
        and parts[1].startswith("year=")
        and parts[2].startswith("month=")
        and parts[3].startswith("day=")
    ):
        try:
            year = int(parts[1].replace("year=", ""))
            month = int(parts[2].replace("month=", ""))
            day = int(parts[3].replace("day=", ""))
            date = datetime(year, month, day)
            destination = (
                destination_root
                / str(year)
                / date.strftime("%b")
                / date.strftime("%d-%b-%Y")
                / Path(*parts[4:])
            )
        except ValueError:
            print(f"Invalid date: {file}")
            skipped_count += 1
            continue
    else:
        # Preserve original structure for files without date partitions
        destination = destination_root / Path(*parts[1:])
    # Create folders
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Copy file
    shutil.copy2(file, destination)
    file_counts[category] += 1


# 6. Display final results
total_processed = sum(file_counts.values())
print("\n" + "=" * 50)
print("DATASET ORGANIZATION COMPLETED")
print("=" * 50)
for category, count in file_counts.items():
    print(f"{category}: {count} files")
print("-" * 50)
print(f"Total processed: {total_processed}")
print(f"Skipped files: {skipped_count}")
print(f"Total Parquet files: {len(files)}")
print("\nDataset saved at:")
print(curitiba)