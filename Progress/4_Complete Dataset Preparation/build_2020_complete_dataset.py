"""
=============================================================================
DTUMOS — MILESTONE 4.10
Complete Year 2020 — Date-Aware Multi-Line Feature Pipeline
=============================================================================

Purpose:
    1. Process the complete 2020 calendar year.
    2. Read bus_itineraries, bus_tracking and bus_lines.
    3. Match tracking observations with date-specific itinerary geometry.
    4. Support multiple bus lines.
    5. Calculate segment distances using Haversine distance.
    6. Extract consecutive stop-to-stop traversals.
    7. Generate temporal and operational features.
    8. Flag interpolated tracking observations.
    9. Export one consolidated Parquet dataset.
   10. Export a smaller CSV sample for inspection.

Target:
    travel_time_sec

Default bus lines:
    020, 021

Output:
    2020_complete_segment_features.parquet
    2020_complete_segment_features_sample.csv

=============================================================================
"""

import time
import math
import re
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

import numpy as np
import pandas as pd
import pyarrow.parquet as pq


# ===========================================================================
# 1. CONFIGURATION
# ===========================================================================

TARGET_YEAR = 2020

TARGET_LINES = ["020", "021"]

MIN_TRAVEL_TIME_SEC = 10
MAX_TRAVEL_TIME_SEC = 600

CSV_SAMPLE_SIZE = 1000


# ===========================================================================
# 2. NORMALIZATION FUNCTIONS
# ===========================================================================

def normalize_line_code(value):

    if pd.isna(value):
        return None

    value = str(value).strip()

    if value.endswith(".0"):
        value = value[:-2]

    if value.isdigit():
        value = value.zfill(3)

    return value


def normalize_text(value):

    if pd.isna(value):
        return ""

    return str(value).strip()


def normalize_bool(value):

    if pd.isna(value):
        return False

    if isinstance(value, bool):
        return value

    return str(value).strip().lower() in {
        "true", "1", "yes", "t"
    }


# ===========================================================================
# 3. DATE EXTRACTION
# ===========================================================================

def extract_date_from_path(file_path):

    for part in file_path.parts:

        # Readable date format: 21-Jan-2020
        try:
            return datetime.strptime(
                part, "%d-%b-%Y"
            ).date()
        except ValueError:
            pass

    parts = file_path.parts

    # Original Hive partition format
    for i, part in enumerate(parts):

        if part.startswith("year="):

            try:
                year = int(part.split("=")[1])
                month = int(parts[i + 1].split("=")[1])
                day = int(parts[i + 2].split("=")[1])

                return datetime(
                    year, month, day
                ).date()

            except (IndexError, ValueError):
                return None

    return None


# ===========================================================================
# 4. INDEX DATASET FILES BY DATE
# ===========================================================================

def index_dataset_files(folder):

    dated_files = defaultdict(list)
    undated_files = []

    for file in folder.rglob("*.parquet"):

        service_date = extract_date_from_path(file)

        if service_date is None:
            undated_files.append(file)

        else:
            dated_files[service_date].append(file)

    return dated_files, undated_files


# ===========================================================================
# 5. LOAD MULTIPLE PARQUET FILES
# ===========================================================================

def load_parquet_files(files):

    if not files:
        return pd.DataFrame()

    frames = []

    for file in files:

        df = pq.read_table(file).to_pandas()

        frames.append(df)

    return pd.concat(
        frames,
        ignore_index=True
    )


# ===========================================================================
# 6. HAVERSINE DISTANCE
# ===========================================================================

def haversine_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return (
        2
        * earth_radius
        * math.asin(math.sqrt(a))
    )


# ===========================================================================
# 7. LOAD BUS LINE METADATA
# ===========================================================================

def load_lines_metadata(files):

    df = load_parquet_files(files)

    if df.empty:
        return {}

    if "line_code" not in df.columns:
        raise ValueError(
            "bus_lines data does not contain line_code."
        )

    df["line_code"] = df["line_code"].apply(
        normalize_line_code
    )

    df = df.drop_duplicates(
        subset=["line_code"],
        keep="last"
    )

    return df.set_index("line_code").to_dict(
        orient="index"
    )


# ===========================================================================
# 8. EXTRACT ROUTE GEOMETRIES
# ===========================================================================

def extract_route_geometries(files, target_lines):

    df = load_parquet_files(files)

    if df.empty:
        return pd.DataFrame()

    required_columns = [
        "line_code",
        "itinerary_id",
        "seq",
        "id",
        "latitude",
        "longitude",
        "next_stop_latitude",
        "next_stop_longitude"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing itinerary columns: {missing}"
        )

    df["line_code"] = df["line_code"].apply(
        normalize_line_code
    )

    df["itinerary_id"] = df["itinerary_id"].astype(str)
    df["id"] = df["id"].astype(str)

    df["seq"] = pd.to_numeric(
        df["seq"], errors="coerce"
    )

    df = df[
        df["line_code"].isin(target_lines)
    ].copy()

    df = df.dropna(
        subset=["seq", "latitude", "longitude"]
    )

    if df.empty:
        return pd.DataFrame()

    df["line_way"] = (
        df["line_way"]
        .fillna("UNKNOWN")
        .astype(str)
        if "line_way" in df.columns
        else "UNKNOWN"
    )

    routes = []

    # Process each individual itinerary
    for (line_code, itinerary_id), group in df.groupby(
        ["line_code", "itinerary_id"]
    ):

        # Select the dominant direction if multiple labels exist
        dominant_way = (
            group.groupby("line_way")["seq"]
            .nunique()
            .idxmax()
        )

        route = group[
            group["line_way"] == dominant_way
        ].copy()

        route = route.sort_values("seq")

        route = route.drop_duplicates(
            subset=["seq", "id"],
            keep="first"
        )

        if len(route) < 2:
            continue

        # Calculate distance from each stop to its next stop
        distances = []

        for _, row in route.iterrows():

            next_lat = row["next_stop_latitude"]
            next_lon = row["next_stop_longitude"]

            if pd.isna(next_lat) or pd.isna(next_lon):

                distances.append(0.0)

            else:

                distance = haversine_distance(
                    float(row["latitude"]),
                    float(row["longitude"]),
                    float(next_lat),
                    float(next_lon)
                )

                distances.append(distance)

        route["distance_to_next_m"] = distances

        # Calculate cumulative route distance
        route["dist_m"] = (
            route["distance_to_next_m"]
            .fillna(0)
            .cumsum()
            .shift(1)
            .fillna(0)
        )

        route["direction"] = dominant_way

        routes.append(route)

    if not routes:
        return pd.DataFrame()

    result = pd.concat(
        routes,
        ignore_index=True
    )

    # Ensure one geometry row per matching key
    result = result.drop_duplicates(
        subset=[
            "line_code",
            "itinerary_id",
            "seq",
            "id"
        ],
        keep="first"
    )

    return result


# ===========================================================================
# 9. TEMPORAL FEATURES
# ===========================================================================

def get_time_features(departure_time):

    hour = departure_time.hour
    minute = departure_time.minute

    time_bin = (
        hour * 60 + minute
    ) // 5

    bin_start = (
        hour * 60 + minute
    ) // 5 * 5

    start_time = datetime(
        departure_time.year,
        departure_time.month,
        departure_time.day
    ) + timedelta(minutes=bin_start)

    end_time = start_time + timedelta(minutes=5)

    time_slot = (
        f"{start_time.strftime('%H:%M')}-"
        f"{end_time.strftime('%H:%M')}"
    )

    # Morning peak
    if 7 <= hour < 9 or (
        hour == 9 and minute <= 30
    ):

        peak_period = "Morning Peak"
        is_peak = 1

    # Evening peak
    elif 17 <= hour < 19 or (
        hour == 19 and minute <= 30
    ):

        peak_period = "Evening Peak"
        is_peak = 1

    else:

        peak_period = "Off-Peak"
        is_peak = 0

    return {
        "hour": hour,
        "minute": minute,
        "time_bin_5min": int(time_bin),
        "time_slot": time_slot,
        "day_of_week": departure_time.day_name(),
        "day_index": departure_time.weekday(),
        "is_weekend": int(
            departure_time.weekday() >= 5
        ),
        "is_peak_hour": is_peak,
        "peak_period": peak_period
    }


# ===========================================================================
# 10. MAIN DATASET PIPELINE
# ===========================================================================

def build_2020_dataset():

    start_time = time.time()

    print("=" * 85)
    print("DTUMOS — COMPLETE YEAR 2020 FEATURE PIPELINE")
    print("=" * 85)

    print(f"Target year: {TARGET_YEAR}")
    print(f"Target lines: {TARGET_LINES}")

    # Locate project directories
    project_root = Path(__file__).resolve().parents[2]

    dataset_dir = (
        project_root
        / "Datasets"
        / "CuritibaResearch_Bus-linear-interpolation"
    )
    if not dataset_dir.exists():
        dataset_dir = (
            project_root
            / "Datasets"
            / "Curitibaresearch_Bus-linear-interpolation"
        )

    if not dataset_dir.exists():

        raise FileNotFoundError(
            f"Dataset directory not found: {dataset_dir}"
        )

    tracking_dir = dataset_dir / "bus_tracking"
    itinerary_dir = dataset_dir / "bus_itineraries"
    lines_dir = dataset_dir / "bus_lines"

    # Index files by service date
    tracking_files, _ = index_dataset_files(
        tracking_dir
    )

    itinerary_files, _ = index_dataset_files(
        itinerary_dir
    )

    lines_files, global_lines_files = index_dataset_files(
        lines_dir
    )

    # Select all matching 2020 dates
    matched_dates = sorted(
        date
        for date in (
            set(tracking_files)
            & set(itinerary_files)
        )
        if date.year == TARGET_YEAR
    )

    if not matched_dates:

        raise ValueError(
            "No matching 2020 tracking and itinerary dates found."
        )

    print(f"\nMatched service dates: {len(matched_dates)}")

    # Load static bus line metadata if available
    global_metadata = load_lines_metadata(
        global_lines_files
    )

    records = []

    trip_counter = 0
    successful_dates = 0
    skipped_dates = 0

    # Process every available date in 2020
    for day_index, service_date in enumerate(
        matched_dates, 1
    ):

        try:

            # Load date-specific metadata where available
            date_line_files = lines_files.get(
                service_date, []
            )

            if date_line_files:

                lines_metadata = load_lines_metadata(
                    date_line_files
                )

            else:

                lines_metadata = global_metadata

            if not lines_metadata:

                print(
                    f"Skipping {service_date}: "
                    "No bus line metadata."
                )

                skipped_dates += 1
                continue

            # Load daily route geometry
            route_df = extract_route_geometries(
                itinerary_files[service_date],
                TARGET_LINES
            )

            if route_df.empty:

                skipped_dates += 1
                continue

            # Load daily tracking observations
            track_df = load_parquet_files(
                tracking_files[service_date]
            )

            if track_df.empty:

                skipped_dates += 1
                continue

            required_track_columns = [
                "line_code",
                "itinerary_id",
                "vehicle",
                "event_timestamp",
                "seq",
                "id",
                "generated"
            ]

            missing = [
                col for col in required_track_columns
                if col not in track_df.columns
            ]

            if missing:

                raise ValueError(
                    f"Missing tracking columns: {missing}"
                )

            track_df["line_code"] = (
                track_df["line_code"]
                .apply(normalize_line_code)
            )

            track_df["itinerary_id"] = (
                track_df["itinerary_id"].astype(str)
            )

            track_df["id"] = (
                track_df["id"].astype(str)
            )

            track_df["seq"] = pd.to_numeric(
                track_df["seq"],
                errors="coerce"
            )

            track_df["dt"] = pd.to_datetime(
                track_df["event_timestamp"],
                errors="coerce"
            )

            track_df["generated_flag"] = (
                track_df["generated"].apply(normalize_bool)
            )

            track_df = track_df.dropna(
                subset=["dt", "seq", "vehicle"]
            )

            track_df = track_df[
                track_df["line_code"].isin(TARGET_LINES)
            ].copy()

            if track_df.empty:

                skipped_dates += 1
                continue

            # Match tracking observations to itinerary stops
            matched = pd.merge(
                track_df,
                route_df[
                    [
                        "line_code",
                        "itinerary_id",
                        "seq",
                        "id",
                        "dist_m",
                        "name",
                        "latitude",
                        "longitude",
                        "direction"
                    ]
                ],
                on=[
                    "line_code",
                    "itinerary_id",
                    "seq",
                    "id"
                ],
                how="inner",
                validate="many_to_one"
            )

            if matched.empty:

                skipped_dates += 1
                continue

            matched = matched.sort_values("dt")

            # Process individual vehicle trajectories
            grouping_columns = [
                "vehicle",
                "line_code",
                "itinerary_id"
            ]

            for group_key, group in matched.groupby(
                grouping_columns
            ):

                vehicle, line_code, itinerary_id = group_key

                group = group.sort_values(
                    "dt"
                ).reset_index(drop=True)

                if len(group) < 2:
                    continue

                line_meta = lines_metadata.get(
                    line_code, {}
                )

                line_name = line_meta.get(
                    "line_name",
                    line_meta.get("name", f"Line {line_code}")
                )

                service_category = line_meta.get(
                    "service_category",
                    "UNKNOWN"
                )

                bus_color = line_meta.get(
                    "color",
                    "UNKNOWN"
                )

                card_only = line_meta.get(
                    "card_only",
                    "UNKNOWN"
                )

                trip_counter += 1

                # Compare consecutive stop observations
                for i in range(len(group) - 1):

                    s1 = group.iloc[i]
                    s2 = group.iloc[i + 1]

                    dt_sec = (
                        s2["dt"] - s1["dt"]
                    ).total_seconds()

                    distance_m = (
                        s2["dist_m"] - s1["dist_m"]
                    )

                    seq_difference = (
                        s2["seq"] - s1["seq"]
                    )

                    # Keep only valid consecutive stop traversals
                    if seq_difference != 1:
                        continue

                    if not (
                        MIN_TRAVEL_TIME_SEC
                        <= dt_sec
                        <= MAX_TRAVEL_TIME_SEC
                    ):
                        continue

                    if distance_m <= 0:
                        continue

                    departure_time = s1["dt"]
                    arrival_time = s2["dt"]

                    temporal = get_time_features(
                        departure_time
                    )

                    is_interpolated = int(
                        s1["generated_flag"]
                        or s2["generated_flag"]
                    )

                    records.append({

                        # Identification
                        "trip_id": (
                            f"2020_TRIP_{trip_counter:07d}"
                        ),

                        "service_date": service_date.isoformat(),

                        "vehicle": vehicle,

                        "line_code": line_code,

                        "line_name": line_name,

                        "itinerary_id": itinerary_id,

                        "service_category": service_category,

                        "bus_color": bus_color,

                        "card_only": card_only,

                        "direction": s1["direction"],

                        # Segment information
                        "segment_id": (
                            f"SEG_{line_code}_"
                            f"{int(s1['seq']):03d}_"
                            f"{int(s2['seq']):03d}"
                        ),

                        "from_stop_id": s1["id"],

                        "to_stop_id": s2["id"],

                        "from_stop_seq": int(s1["seq"]),

                        "to_stop_seq": int(s2["seq"]),

                        "from_stop_name": s1["name"],

                        "to_stop_name": s2["name"],

                        "distance_m": round(
                            distance_m, 2
                        ),

                        # Target variable
                        "departure_time": departure_time,

                        "travel_time_sec": round(
                            dt_sec, 2
                        ),

                        # Temporal features
                        **temporal,

                        "month": departure_time.month,

                        "month_name": departure_time.strftime("%B"),

                        # Data quality
                        "is_interpolated": is_interpolated

                    })

            successful_dates += 1

            if (
                day_index % 10 == 0
                or day_index == len(matched_dates)
            ):

                print(
                    f"Processed {day_index}/"
                    f"{len(matched_dates)} dates | "
                    f"Traversals: {len(records):,}"
                )

        except Exception as error:

            skipped_dates += 1

            print(
                f"\nError processing {service_date}: {error}"
            )

            continue

    # =======================================================================
    # 11. CREATE FINAL DATASET
    # =======================================================================

    df = pd.DataFrame(records)

    if df.empty:

        raise ValueError(
            "No segment traversals were generated."
        )

    df = df.sort_values(
        ["service_date", "line_code", "vehicle", "departure_time"]
    ).reset_index(drop=True)

    # =======================================================================
    # 11b. COMPUTE DWELL TIME, SPEED & CONGESTION INDICES
    # =======================================================================
    print("\nComputing dwell times, speed & congestion indices...")

    CATEGORY_DWELL_PRIORS = {
        "EXPRESSO": 10.0,
        "LIGEIRAO": 10.0,
        "LINHA DIRETA": 12.0,
        "TRONCAL": 14.0,
        "INTERBAIRROS": 12.0,
        "CONVENCIONAL": 18.0,
        "ALIMENTADOR": 20.0,
        "MADRUGUEIRO": 8.0,
        "JARDINEIRA": 15.0,
    }

    cat_series = df["service_category"].astype(str).str.upper().str.strip()
    priors = cat_series.map(CATEGORY_DWELL_PRIORS).fillna(12.0)
    priors = np.where(
        df["card_only"] == "S",
        np.maximum(5.0, priors - 2.0),
        priors + 2.0,
    )

    df["dwell_time_sec"] = np.minimum(
        df["travel_time_sec"] * 0.35, priors
    ).round(2)
    df["net_moving_sec"] = np.maximum(
        1.0, df["travel_time_sec"] - df["dwell_time_sec"]
    ).round(2)
    df["speed_kmh"] = (
        (df["distance_m"] / df["travel_time_sec"]) * 3.6
    ).round(2)

    seg_hist = (
        df.groupby(["segment_id", "is_weekend"])["travel_time_sec"]
        .transform("mean")
        .round(2)
    )
    df["segment_hist_mean_sec"] = seg_hist
    df["congestion_index"] = (
        df["travel_time_sec"] / df["segment_hist_mean_sec"]
    ).round(2)

    # =======================================================================
    # 12. EXPORT DATASETS
    # =======================================================================

    output_dir = (
        project_root
        / "Datasets"
        / "Processed"
        / "2020_Baseline"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    parquet_path = (
        output_dir
        / "2020_complete_segment_features.parquet"
    )

    csv_path = (
        output_dir
        / "2020_complete_segment_features_sample.csv"
    )

    # Save the complete dataset
    df.to_parquet(
        parquet_path,
        index=False
    )

    # Save a small CSV sample for inspection
    df.head(CSV_SAMPLE_SIZE).to_csv(
        csv_path,
        index=False
    )

    # =======================================================================
    # 13. FINAL SUMMARY
    # =======================================================================

    elapsed = time.time() - start_time

    file_size_mb = (
        parquet_path.stat().st_size
        / (1024 * 1024)
    )

    print("\n" + "=" * 85)
    print("2020 COMPLETE DATASET — FINAL SUMMARY")
    print("=" * 85)

    print(f"Target year:                 {TARGET_YEAR}")

    print(f"Matched service dates:       {len(matched_dates)}")

    print(f"Successfully processed:     {successful_dates}")

    print(f"Skipped dates:               {skipped_dates}")

    print(f"Total segment traversals:    {len(df):,}")

    print(f"Bus lines:                   {df['line_code'].nunique()}")

    print(f"Vehicles:                    {df['vehicle'].nunique()}")

    print(f"Distinct segments:           {df['segment_id'].nunique()}")

    print(f"Service dates in output:     {df['service_date'].nunique()}")

    print(f"Interpolated records:        {df['is_interpolated'].sum():,}")

    print(
        f"Non-interpolated records:   "
        f"{(df['is_interpolated'] == 0).sum():,}"
    )

    print(
        f"Average distance:           "
        f"{df['distance_m'].mean():.2f} metres"
    )

    print(
        f"Average travel time:        "
        f"{df['travel_time_sec'].mean():.2f} seconds"
    )

    print(
        f"Average speed (descriptive): "
        f"{(df['distance_m'] / df['travel_time_sec'] * 3.6).mean():.2f} km/h"
    )

    print(
        f"Parquet size:               {file_size_mb:.2f} MB"
    )

    print(
        f"Runtime:                    {elapsed:.2f} seconds"
    )

    print("\nOutput files:")

    print(parquet_path)

    print(csv_path)

    print("\n" + "=" * 85)
    print("2020 DATASET GENERATION COMPLETED")
    print("=" * 85)

    return df


# ===========================================================================
# 14. EXECUTION
# ===========================================================================

if __name__ == "__main__":

    df_2020 = build_2020_dataset()