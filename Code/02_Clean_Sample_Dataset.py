# 1. Importing Libraries
from pathlib import Path
from collections import Counter

import pandas as pd
import numpy as np
import pyarrow.parquet as pq


# 2. Setting Dataset Paths
project_dir = Path(__file__).resolve().parent.parent

# Check for both casing variants
dataset_dir = project_dir / "Datasets" / "CuritibaResearch_Bus-linear-interpolation"
if not dataset_dir.exists():
    dataset_dir = project_dir / "Datasets" / "Curitibaresearch_Bus-linear-interpolation"

itin_dir = dataset_dir / "bus_itineraries"
track_dir = dataset_dir / "bus_tracking"

# Search recursively across date-partitioned folders
itin_files = sorted(list(itin_dir.rglob("*.parquet")))
track_files = sorted(list(track_dir.rglob("*.parquet")))

print("Itinerary Files:", len(itin_files))
print("Tracking Files:", len(track_files))


# 3. Initialising Counters
route_counts = Counter()
itinerary_counts = Counter()
tracking_route_counts = Counter()
generated_counts = Counter()

total_itinerary_records = 0
total_tracking_records = 0

timestamp_min = None
timestamp_max = None

delta_samples = []
distance_samples = []


# 4. Analysing Itinerary Data
print("\nAnalysing Itinerary Files...")

for file in itin_files:

    df = pq.read_table(
        file,
        columns=[
            "line_code",
            "itinerary_id",
            "line_way",
            "latitude",
            "longitude",
            "next_stop_latitude",
            "next_stop_longitude",
            "next_stop_delta_s"
        ]
    ).to_pandas()

    total_itinerary_records += len(df)

    route_counts.update(df["line_code"].dropna().astype(str))

    itinerary_counts.update(
        df[["line_code", "itinerary_id", "line_way"]]
        .drop_duplicates()
        .itertuples(index=False, name=None)
    )

    # 5. Comparing Delta Values with Geographic Distance
    sample = df.head(1000).copy()

    lat1 = np.radians(sample["latitude"].to_numpy(dtype=float))
    lon1 = np.radians(sample["longitude"].to_numpy(dtype=float))
    lat2 = np.radians(sample["next_stop_latitude"].to_numpy(dtype=float))
    lon2 = np.radians(sample["next_stop_longitude"].to_numpy(dtype=float))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    )

    distance = 6371000 * 2 * np.arcsin(np.sqrt(a))

    delta = sample["next_stop_delta_s"].to_numpy(dtype=float)

    valid = (
        np.isfinite(delta)
        & np.isfinite(distance)
        & (distance > 0)
        & (delta > 0)
    )

    delta_samples.extend(delta[valid].tolist())
    distance_samples.extend(distance[valid].tolist())


# 6. Analysing Tracking Data
print("\nAnalysing Tracking Files...")

for index, file in enumerate(track_files, start=1):

    df = pq.read_table(
        file,
        columns=[
            "line_code",
            "itinerary_id",
            "vehicle",
            "event_timestamp",
            "generated"
        ]
    ).to_pandas()

    total_tracking_records += len(df)

    tracking_route_counts.update(
        df[["line_code", "itinerary_id"]]
        .drop_duplicates()
        .itertuples(index=False, name=None)
    )

    generated_counts.update(
        df["generated"].fillna("Missing").astype(str)
    )

    timestamps = pd.to_datetime(
        df["event_timestamp"],
        errors="coerce"
    ).dropna()

    if not timestamps.empty:

        file_min = timestamps.min()
        file_max = timestamps.max()

        timestamp_min = (
            file_min if timestamp_min is None
            else min(timestamp_min, file_min)
        )

        timestamp_max = (
            file_max if timestamp_max is None
            else max(timestamp_max, file_max)
        )

    if index % 100 == 0:
        print(f"Processed {index}/{len(track_files)} tracking files")


# 7. Displaying Route Coverage
print("\n========== ROUTE COVERAGE ==========")

print("Unique Routes:", len(route_counts))
print("Unique Route-Itinerary-Direction Combinations:", len(itinerary_counts))
print("Tracking Route-Itinerary Combinations:", len(tracking_route_counts))

print("\nTop 15 Routes by Itinerary Records:")

for route, count in route_counts.most_common(15):
    print(route, ":", count)


# 8. Displaying Tracking Quality
print("\n========== TRACKING QUALITY ==========")

print("Total Tracking Records:", total_tracking_records)

for status, count in generated_counts.items():
    print(f"Generated = {status}: {count:,}")

print("\nTimestamp Range:")
print("Start:", timestamp_min)
print("End:", timestamp_max)


# 9. Analysing next_stop_delta_s
print("\n========== DISTANCE / DELTA ANALYSIS ==========")

if delta_samples:

    delta_array = np.array(delta_samples)
    distance_array = np.array(distance_samples)

    print("Valid Samples:", len(delta_array))

    print("\nnext_stop_delta_s:")
    print(pd.Series(delta_array).describe())

    print("\nGeographic Distance (metres):")
    print(pd.Series(distance_array).describe())

    correlation = np.corrcoef(
        delta_array,
        distance_array
    )[0, 1]

    print("\nCorrelation with Geographic Distance:", round(correlation, 4))

else:
    print("No valid samples available.")


# 10. Final Summary
print("\n========== FINAL SUMMARY ==========")

print("Itinerary Records:", f"{total_itinerary_records:,}")
print("Tracking Records:", f"{total_tracking_records:,}")
print("Unique Routes:", len(route_counts))
print("Unique Itineraries:", len(itinerary_counts))

print("\nQuality analysis completed.")