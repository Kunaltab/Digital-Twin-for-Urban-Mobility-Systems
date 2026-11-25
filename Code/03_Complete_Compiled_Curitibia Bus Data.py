"""
=============================================================================
DTUMOS: Complete Curitiba Bus Dataset Compilation (Single Parquet File)
=============================================================================
Purpose:
    Fast, vectorized compilation pipeline for the complete Curitiba BRT transit
    dataset into a unified, model-ready SINGLE PARQUET FILE containing all
    features engineered across Milestones 1, 2, 3, and 4:
      - Milestone 1: Stop Dwell Time (dwell_time_sec) & Net Moving Time (net_moving_sec)
      - Milestone 2: Stop-to-Stop Road Segments (segment_id), 5-Minute Time Bins
                     (time_bin_5min, time_slot), Rush Hours, and Congestion Index
      - Milestone 3: Longitudinal Multi-Vehicle Trips (trip_id, vehicle, line_code)
      - Milestone 4: Date-Aware Operational Metadata (service_category, bus_color,
                     card_only, direction), Quality Flags (is_interpolated), and
                     Weekend-Stratified Segment Traffic Baselines (segment_hist_mean_sec)

Output:
    Single Parquet File:
      Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet
    CSV Preview Sample (1,000 rows):
      Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features_sample.csv

Execution:
    python "Code/03_Complete_Compiled_Curitibia Bus Data.py"
=============================================================================
"""

import os
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


# ===========================================================================
# 1. DEFAULT CONFIGURATION
# ===========================================================================

DEFAULT_TARGET_YEARS = "all"  # Processes all available years (2017-2026)
DEFAULT_TARGET_LINES = "all"  # Processes all bus lines in Curitiba
CSV_SAMPLE_SIZE = 1000

# Category-specific baseline dwell priors (Milestones 1 & 4)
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

# Canonical 38-feature schema combining Milestones 1, 2, 3, and 4
OUTPUT_SCHEMA = pa.schema([
    ("trip_id", pa.string()),
    ("service_date", pa.string()),
    ("vehicle", pa.string()),
    ("line_code", pa.string()),
    ("line_name", pa.string()),
    ("itinerary_id", pa.string()),
    ("service_category", pa.string()),
    ("bus_color", pa.string()),
    ("card_only", pa.string()),
    ("direction", pa.string()),
    ("segment_id", pa.string()),
    ("from_stop_id", pa.string()),
    ("to_stop_id", pa.string()),
    ("from_stop_seq", pa.int64()),
    ("to_stop_seq", pa.int64()),
    ("from_stop_name", pa.string()),
    ("to_stop_name", pa.string()),
    ("distance_m", pa.float64()),
    ("departure_time", pa.timestamp("ns")),
    ("arrival_time", pa.timestamp("ns")),
    ("travel_time_sec", pa.float64()),        # Target Variable (y)
    ("dwell_time_sec", pa.float64()),         # Milestone 1: Stop Dwell Time
    ("net_moving_sec", pa.float64()),         # Milestone 1: Pure Driving Time
    ("speed_kmh", pa.float64()),              # Milestone 2: Traversal Speed
    ("hour", pa.int64()),
    ("minute", pa.int64()),
    ("time_bin_5min", pa.int64()),            # Milestone 2: 5-min Interval Bin (0..287)
    ("time_slot", pa.string()),               # Milestone 2: Time Window (e.g. 07:15-07:20)
    ("day_of_week", pa.string()),
    ("day_index", pa.int64()),
    ("is_weekend", pa.int64()),
    ("is_peak_hour", pa.int64()),             # Milestone 2: Rush-Hour Flag
    ("peak_period", pa.string()),             # Milestone 2: Morning/Evening/Off-Peak
    ("segment_hist_mean_sec", pa.float64()),  # Milestone 2 & 4: Link Traffic Baseline
    ("congestion_index", pa.float64()),       # Milestone 2 & 4: Congestion Ratio (>1.0 = Delay)
    ("month", pa.int64()),
    ("year", pa.int64()),
    ("is_interpolated", pa.int64()),          # Milestone 4: GPS Quality Flag (1=Interpolated)
])


# ===========================================================================
# 2. DATE EXTRACTION HELPER
# ===========================================================================

def extract_date_from_path(file_path):
    """Extract calendar date from Hive partitions or organized folder names."""
    parts = Path(file_path).parts
    for part in parts:
        try:
            return datetime.strptime(part, "%d-%b-%Y").date()
        except ValueError:
            pass

    year = month = day = None
    for part in parts:
        if part.startswith("year="):
            try:
                year = int(part.replace("year=", ""))
            except ValueError:
                pass
        elif part.startswith("month="):
            try:
                month = int(part.replace("month=", ""))
            except ValueError:
                pass
        elif part.startswith("day="):
            try:
                day = int(part.replace("day=", ""))
            except ValueError:
                pass

    if year and month and day:
        try:
            return datetime(year, month, day).date()
        except ValueError:
            pass
    return None


# ===========================================================================
# 3. VECTORIZED SINGLE-FILE COMPILER ENGINE
# ===========================================================================

class CompleteCuritibaCompiler:
    """Streams and compiles the complete Curitiba dataset into a single Parquet file."""

    def __init__(
        self,
        target_years=None,
        target_lines=None,
        max_dates=None,
        output_dir=None,
        output_file=None,
    ):
        self.project_root = Path(__file__).resolve().parent.parent

        # Locate raw Curitiba dataset
        self.dataset_dir = self.project_root / "Datasets" / "CuritibaResearch_Bus-linear-interpolation"
        if not self.dataset_dir.exists():
            self.dataset_dir = self.project_root / "Datasets" / "Curitibaresearch_Bus-linear-interpolation"
        if not self.dataset_dir.exists():
            raise FileNotFoundError(f"Raw Curitiba dataset directory not found at: {self.dataset_dir}")

        self.tracking_dir = self.dataset_dir / "bus_tracking"
        self.itinerary_dir = self.dataset_dir / "bus_itineraries"
        self.lines_dir = self.dataset_dir / "bus_lines"

        # Years to compile
        if target_years is None or (isinstance(target_years, str) and target_years.lower() == "all"):
            self.target_years = "all"
        else:
            self.target_years = [int(y) for y in target_years]

        # Lines to compile
        if target_lines is None or (isinstance(target_lines, str) and target_lines.lower() == "all"):
            self.target_lines = "all"
        else:
            self.target_lines = [str(l).strip().zfill(3) for l in target_lines]

        self.max_dates = max_dates

        # Output paths
        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = self.project_root / "Datasets" / "Processed" / "Final_Complete_Curitiba_Compiled"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        if output_file:
            self.parquet_path = Path(output_file)
        else:
            self.parquet_path = self.output_dir / "curitiba_complete_features.parquet"

        self.csv_sample_path = self.output_dir / "curitiba_complete_features_sample.csv"

    def _index_files(self, folder):
        """Index Parquet files by service date."""
        dated_files = defaultdict(list)
        undated_files = []
        for file in folder.rglob("*.parquet"):
            service_date = extract_date_from_path(file)
            if service_date:
                dated_files[service_date].append(file)
            else:
                undated_files.append(file)
        return dated_files, undated_files

    def _load_metadata(self, files):
        """Load operational line metadata without filters."""
        if not files:
            return pd.DataFrame()
        frames = []
        for f in files:
            try:
                frames.append(pq.read_table(f).to_pandas())
            except Exception:
                continue
        if not frames:
            return pd.DataFrame()
        df = pd.concat(frames, ignore_index=True)
        if "line_code" not in df.columns:
            return pd.DataFrame()
        df["line_code"] = df["line_code"].astype(str).str.strip().str.replace(".0", "", regex=False).str.zfill(3)
        return df.drop_duplicates(subset=["line_code"], keep="last")

    def run(self):
        """Streams and compiles the complete dataset date-by-date into a SINGLE Parquet file."""
        start_time = time.time()
        print("=" * 85)
        print("🚍 COMPLETE CURITIBA BUS COMPILATION: SINGLE PARQUET FILE (ALL FEATURES)")
        print("=" * 85)
        print(f"Dataset root:         {self.dataset_dir}")
        print(f"Target years:         {self.target_years if self.target_years != 'all' else 'ALL available years (2017-2026)'}")
        print(f"Target lines:         {self.target_lines if self.target_lines != 'all' else 'ALL bus lines'}")
        print(f"Single Parquet File:  {self.parquet_path}")

        # 1. Index available dates
        print("\n[Step 1] Indexing raw Parquet files across date partitions...")
        track_files, _ = self._index_files(self.tracking_dir)
        itin_files, _ = self._index_files(self.itinerary_dir)
        lines_files, global_lines = self._index_files(self.lines_dir)

        print(f"  • Tracking dates discovered:  {len(track_files):,}")
        print(f"  • Itinerary dates discovered: {len(itin_files):,}")
        print(f"  • Line metadata dates:        {len(lines_files):,}")

        # Match dates
        common_dates = sorted(set(track_files.keys()) & set(itin_files.keys()))
        if self.target_years != "all" and self.target_years:
            target_year_set = set(self.target_years)
            matched_dates = [d for d in common_dates if d.year in target_year_set]
        else:
            matched_dates = common_dates

        if not matched_dates:
            available_years = sorted(list(set(d.year for d in common_dates)))
            raise ValueError(
                f"No matching dates found for specified years: {self.target_years}.\n"
                f"Available years in this dataset are: {available_years}\n"
                f"Note: Years 2021 and 2023 were not collected in the Curitiba open data release."
            )

        if self.max_dates:
            matched_dates = matched_dates[: self.max_dates]

        print(f"  ✓ Matched dates to compile:   {len(matched_dates):,} dates")

        global_meta_df = self._load_metadata(global_lines)

        # 2. Open ParquetWriter for the Single Parquet File
        print(f"\n[Step 2] Initializing single Parquet file at:\n  → {self.parquet_path}")
        if self.parquet_path.exists():
            self.parquet_path.unlink()

        writer = pq.ParquetWriter(self.parquet_path, schema=OUTPUT_SCHEMA, compression="snappy")

        total_traversals = 0
        total_dates_compiled = 0
        preview_sample_records = []
        trip_counter = 0

        try:
            for idx, s_date in enumerate(matched_dates, 1):
                try:
                    date_start = time.time()

                    # Load metadata
                    daily_line_files = lines_files.get(s_date, [])
                    meta_df = self._load_metadata(daily_line_files) if daily_line_files else global_meta_df

                    # Load itineraries and tracking
                    df_itin = pd.concat([pq.read_table(f).to_pandas() for f in itin_files[s_date]], ignore_index=True)
                    df_track = pd.concat([pq.read_table(f).to_pandas() for f in track_files[s_date]], ignore_index=True)

                    if df_itin.empty or df_track.empty:
                        continue

                    # Normalize keys
                    df_itin["line_code"] = df_itin["line_code"].astype(str).str.strip().str.replace(".0", "", regex=False).str.zfill(3)
                    df_track["line_code"] = df_track["line_code"].astype(str).str.strip().str.replace(".0", "", regex=False).str.zfill(3)
                    df_itin["itinerary_id"] = df_itin["itinerary_id"].astype(str)
                    df_track["itinerary_id"] = df_track["itinerary_id"].astype(str)
                    df_itin["id"] = df_itin["id"].astype(str)
                    df_track["id"] = df_track["id"].astype(str)
                    df_itin["seq"] = pd.to_numeric(df_itin["seq"], errors="coerce")
                    df_track["seq"] = pd.to_numeric(df_track["seq"], errors="coerce")
                    df_track["dt"] = pd.to_datetime(df_track["event_timestamp"], errors="coerce")

                    # Filter lines if requested
                    if self.target_lines != "all" and self.target_lines is not None:
                        df_itin = df_itin[df_itin["line_code"].isin(self.target_lines)]
                        df_track = df_track[df_track["line_code"].isin(self.target_lines)]
                        if df_itin.empty or df_track.empty:
                            continue

                    # Merge line metadata into tracking
                    if not meta_df.empty and "line_code" in meta_df.columns:
                        meta_cols = [c for c in ["line_code", "service_category", "line_name", "color", "card_only"] if c in meta_df.columns]
                        df_track = pd.merge(df_track, meta_df[meta_cols], on="line_code", how="left")

                    # Cumulative route distance (computed strictly within each itinerary)
                    df_itin = df_itin.sort_values(["line_code", "itinerary_id", "seq"]).drop_duplicates(["line_code", "itinerary_id", "seq", "id"]).reset_index(drop=True)
                    if "next_stop_delta_s" in df_itin.columns:
                        delta_s = df_itin["next_stop_delta_s"].fillna(0.0)
                        df_itin["dist_m"] = delta_s.groupby([df_itin["line_code"], df_itin["itinerary_id"]]).cumsum() - delta_s
                    else:
                        df_itin["dist_m"] = 0.0

                    itin_merge_cols = ["line_code", "itinerary_id", "seq", "id", "name", "dist_m"]
                    if "line_way" in df_itin.columns:
                        itin_merge_cols.append("line_way")

                    # Join tracking observations with itinerary
                    merged = pd.merge(
                        df_track,
                        df_itin[itin_merge_cols],
                        on=["line_code", "itinerary_id", "seq", "id"],
                        how="inner",
                    )
                    if merged.empty:
                        continue

                    merged = merged.sort_values(["vehicle", "line_code", "itinerary_id", "dt"]).reset_index(drop=True)

                    # Vectorized transition check
                    same_trip = (
                        (merged["vehicle"] == merged["vehicle"].shift(-1))
                        & (merged["line_code"] == merged["line_code"].shift(-1))
                        & (merged["itinerary_id"] == merged["itinerary_id"].shift(-1))
                    )
                    d_seq = merged["seq"].shift(-1) - merged["seq"]
                    dt_sec = (merged["dt"].shift(-1) - merged["dt"]).dt.total_seconds()
                    dist_m = merged["dist_m"].shift(-1) - merged["dist_m"]

                    # Natural ground-truth validity: strictly consecutive stops (d_seq == 1), positive time, positive distance
                    mask = same_trip & (d_seq == 1) & (dt_sec > 0) & (dist_m > 0)
                    if not mask.any():
                        continue

                    dep_time = merged["dt"][mask]
                    arr_time = merged["dt"].shift(-1)[mask]
                    t_sec = dt_sec[mask].round(2)
                    d_m = dist_m[mask].round(2)

                    # Temporal features
                    hours = dep_time.dt.hour
                    minutes = dep_time.dt.minute
                    bin_5min = ((hours * 60 + minutes) // 5).astype(int)
                    end_total_min = bin_5min * 5 + 5
                    time_slot = [
                        f"{h:02d}:{(m // 5) * 5:02d}-{(em // 60) % 24:02d}:{em % 60:02d}"
                        for h, m, em in zip(hours, minutes, end_total_min)
                    ]
                    is_weekend = (dep_time.dt.weekday >= 5).astype(int)

                    # Peak-hour classification
                    is_morning = (7 <= hours) & (hours < 9) | ((hours == 9) & (minutes <= 30))
                    is_evening = (17 <= hours) & (hours < 19) | ((hours == 19) & (minutes <= 30))
                    is_peak = (is_morning | is_evening).astype(int)

                    peak_periods = np.where(
                        is_morning,
                        "Morning Peak (07:00-09:30)",
                        np.where(is_evening, "Evening Peak (17:00-19:30)", "Off-Peak"),
                    )

                    gen_col = "generated" in merged.columns
                    is_interpolated = (
                        (merged["generated"].fillna(False).astype(bool) | merged["generated"].shift(-1).fillna(False).astype(bool))[mask].astype(int)
                        if gen_col
                        else np.zeros(mask.sum(), dtype=int)
                    )

                    from_seq = merged["seq"][mask].astype(int)
                    to_seq = merged["seq"].shift(-1)[mask].astype(int)
                    l_code = merged["line_code"][mask]
                    seg_id = [f"SEG_{l}_{fs:03d}_{ts:03d}" for l, fs, ts in zip(l_code, from_seq, to_seq)]

                    # Dwell time estimation (Milestones 1 & 4)
                    service_cat = merged["service_category"][mask].fillna("UNKNOWN").astype(str).str.upper().str.strip()
                    cat_priors = service_cat.map(CATEGORY_DWELL_PRIORS).fillna(12.0)
                    card_mode = merged["card_only"][mask].fillna("N").astype(str).str.upper().str.strip()
                    adjusted_priors = np.where(card_mode == "S", np.maximum(5.0, cat_priors - 2.0), cat_priors + 2.0)

                    dwell_time = np.minimum(t_sec * 0.35, adjusted_priors).round(2)
                    net_moving = np.maximum(1.0, t_sec - dwell_time).round(2)
                    speed = ((d_m / t_sec) * 3.6).round(2)

                    # Trip IDs: group contiguous traversals per (vehicle, line_code, itinerary_id) with <= 15 min gap
                    dep_ts = dep_time.reset_index(drop=True)
                    arr_ts = arr_time.reset_index(drop=True)
                    veh_s = merged["vehicle"][mask].reset_index(drop=True)
                    line_s = l_code.reset_index(drop=True)
                    itin_s = merged["itinerary_id"][mask].reset_index(drop=True)
                    gap_sec = (dep_ts - arr_ts.shift(1)).dt.total_seconds().fillna(0.0)
                    new_trip = (
                        (veh_s != veh_s.shift(1))
                        | (line_s != line_s.shift(1))
                        | (itin_s != itin_s.shift(1))
                        | (gap_sec > 900.0)
                        | (gap_sec < 0.0)
                    )
                    trip_nums = trip_counter + new_trip.cumsum() - 1
                    trip_ids = [f"TRIP_{s_date.year}_{int(t):07d}" for t in trip_nums]
                    trip_counter += int(new_trip.sum())

                    # Segment same-day baseline & Congestion Index (recompute on train split before modeling)
                    temp_df = pd.DataFrame({"segment_id": seg_id, "is_weekend": is_weekend.values, "travel_time_sec": t_sec.values})
                    seg_hist = temp_df.groupby(["segment_id", "is_weekend"])["travel_time_sec"].transform("mean").round(2)
                    congestion_idx = (t_sec.values / seg_hist).round(2)

                    df_date = pd.DataFrame({
                        "trip_id": trip_ids,
                        "service_date": s_date.isoformat(),
                        "vehicle": merged["vehicle"][mask].astype(str).values,
                        "line_code": l_code.astype(str).values,
                        "line_name": merged["line_name"][mask].fillna("UNKNOWN").astype(str).values if "line_name" in merged.columns else "UNKNOWN",
                        "itinerary_id": merged["itinerary_id"][mask].astype(str).values,
                        "service_category": service_cat.values,
                        "bus_color": merged["color"][mask].fillna("UNKNOWN").astype(str).values if "color" in merged.columns else "UNKNOWN",
                        "card_only": card_mode.values,
                        "direction": merged["line_way"][mask].fillna("UNKNOWN").astype(str).values if "line_way" in merged.columns else "UNKNOWN",
                        "segment_id": seg_id,
                        "from_stop_id": merged["id"][mask].astype(str).values,
                        "to_stop_id": merged["id"].shift(-1)[mask].astype(str).values,
                        "from_stop_seq": from_seq.values,
                        "to_stop_seq": to_seq.values,
                        "from_stop_name": merged["name"][mask].fillna("UNKNOWN").astype(str).values,
                        "to_stop_name": merged["name"].shift(-1)[mask].fillna("UNKNOWN").astype(str).values,
                        "distance_m": d_m.values,
                        "departure_time": dep_time.values,
                        "arrival_time": arr_time.values,
                        "travel_time_sec": t_sec.values,
                        "dwell_time_sec": dwell_time.values,
                        "net_moving_sec": net_moving.values,
                        "speed_kmh": speed.values,
                        "hour": hours.values,
                        "minute": minutes.values,
                        "time_bin_5min": bin_5min.values,
                        "time_slot": time_slot,
                        "day_of_week": dep_time.dt.day_name().values,
                        "day_index": dep_time.dt.weekday.values,
                        "is_weekend": is_weekend.values,
                        "is_peak_hour": is_peak.values,
                        "peak_period": peak_periods,
                        "segment_hist_mean_sec": seg_hist.values,
                        "congestion_index": congestion_idx.values,
                        "month": dep_time.dt.month.values,
                        "year": dep_time.dt.year.values,
                        "is_interpolated": is_interpolated.values if isinstance(is_interpolated, pd.Series) else is_interpolated,
                    })

                    # Stream batch directly into the single Parquet file
                    table = pa.Table.from_pandas(df_date, schema=OUTPUT_SCHEMA, preserve_index=False)
                    writer.write_table(table)

                    total_traversals += len(df_date)
                    total_dates_compiled += 1

                    # Collect preview rows
                    if len(preview_sample_records) < CSV_SAMPLE_SIZE:
                        needed = CSV_SAMPLE_SIZE - len(preview_sample_records)
                        preview_sample_records.extend(df_date.iloc[:needed].to_dict(orient="records"))

                    elapsed_date = time.time() - date_start
                    if idx % 10 == 0 or idx == len(matched_dates) or idx <= 3:
                        print(f"  → [{idx}/{len(matched_dates)}] {s_date}: {len(df_date):,} traversals ({elapsed_date:.2f}s) | Total in file: {total_traversals:,}")

                except Exception as e:
                    print(f"  ⚠️ Error processing {s_date}: {e}")
                    continue

        finally:
            writer.close()

        # Save sample CSV
        if preview_sample_records:
            sample_df = pd.DataFrame(preview_sample_records)
            sample_df.head(CSV_SAMPLE_SIZE).to_csv(self.csv_sample_path, index=False)
            print(f"\n  ✓ Saved CSV Sample Preview (1,000 rows): {self.csv_sample_path}")

        total_elapsed = time.time() - start_time
        file_size_mb = self.parquet_path.stat().st_size / (1024 * 1024)

        print("\n" + "=" * 85)
        print("✅ SINGLE PARQUET FILE COMPILATION COMPLETED SUCCESSFULLY")
        print("=" * 85)
        print(f"Total Service Dates Compiled: {total_dates_compiled} / {len(matched_dates)}")
        print(f"Total Clean Traversal Samples: {total_traversals:,}")
        print(f"Single Parquet Output File:   {self.parquet_path} ({file_size_mb:.2f} MB)")
        print(f"CSV Sample File (1,000 rows): {self.csv_sample_path}")
        print(f"Total Features Included:      {len(OUTPUT_SCHEMA)} columns")
        print(f"Total Execution Time:         {total_elapsed:.1f} seconds")
        print("\nHow to load the complete dataset in Python for model training:")
        print("  import pandas as pd")
        print(f"  df = pd.read_parquet('{self.parquet_path}')")
        print("=" * 85)


# ===========================================================================
# 4. CLI INTERFACE
# ===========================================================================

def parse_args():
    parser = argparse.ArgumentParser(
        description="Compile complete Curitiba bus transit dataset into a SINGLE Parquet file with all features."
    )
    parser.add_argument(
        "--years",
        nargs="+",
        default=["all"],
        help="Target years to compile (e.g. 'all' or 2017 2018 2019 2020 2022). Default: 'all'",
    )
    parser.add_argument(
        "--lines",
        nargs="+",
        default=["all"],
        help="Target line codes (e.g. 'all' or 020 021 303). Default: 'all'",
    )
    parser.add_argument(
        "--max-dates",
        type=int,
        default=None,
        help="Optional limit on number of dates to compile (useful for testing). Default: None (all)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Custom output directory for compiled Parquet file.",
    )
    parser.add_argument(
        "--output-file",
        type=str,
        default=None,
        help="Custom file path for the single compiled Parquet file.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    # Parse years (supports both space-separated and comma-separated)
    raw_years = []
    for item in args.years:
        for sub in str(item).split(","):
            sub = sub.strip()
            if sub:
                raw_years.append(sub)

    if "all" in [y.lower() for y in raw_years]:
        target_years = "all"
    else:
        target_years = [int(y) for y in raw_years]

    # Parse lines (supports both space-separated and comma-separated)
    raw_lines = []
    for item in args.lines:
        for sub in str(item).split(","):
            sub = sub.strip()
            if sub:
                raw_lines.append(sub)

    if "all" in [l.lower() for l in raw_lines]:
        target_lines = "all"
    else:
        target_lines = raw_lines

    compiler = CompleteCuritibaCompiler(
        target_years=target_years,
        target_lines=target_lines,
        max_dates=args.max_dates,
        output_dir=args.output_dir,
        output_file=args.output_file,
    )
    compiler.run()
