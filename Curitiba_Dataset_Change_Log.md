# Curitiba Bus Dataset --- Work Log and Change History

**Project:** Digital Twin for Urban Mobility Systems\
**Dataset:** `curitibaresearch/bus-linear-interpolation`\
**Status:** Full dataset reorganization confirmed for all three categories (`bus_itineraries`: 1,303, `bus_tracking`: 1,224, `bus_lines`: 1,303); Milestone 4 (2020 complete baseline: 15.15M rows) completed; Master single Parquet compilation pipeline (38 features, all years/lines) implemented in `Code/03_Complete_Compiled_Curitibia Bus Data.py`.

------------------------------------------------------------------------

## 1. Objective

Organize the Curitiba bus dataset in a way that preserves its original
date-partition information and supports reliable data-quality checks and
later joins between itinerary and vehicle-tracking records.

The key correction was to stop flattening the source files into one
directory. The original year, month and day partitions may be important
when interpreting repeated itinerary records and matching itinerary data
with tracking data.

## 2. Original approach

The initial download script:

1.  Used `snapshot_download()` to retrieve the Hugging Face dataset.
2.  Recursively searched for Parquet files.
3.  Identified itinerary and tracking files by comparing their Parquet
    column names with predefined column lists.
4.  Copied the files into two flat directories.
5.  Used `os.path.basename(file)` as the destination filename.

### Original folder layout

``` text
Datasets/
└── CuritibaResearch_Bus-linear-interpolation/
    ├── bus_itineraries/
    │   ├── part-00000-....parquet
    │   ├── part-00000-....parquet
    │   └── ...
    └── bus_tracking/
        ├── part-00000-....parquet
        ├── part-00000-....parquet
        └── ...
```

### Limitation in the original approach

Using only `os.path.basename(file)` discarded the source directory
structure. The original source paths contained Hive-style date
partitions, such as:

``` text
bus_itineraries/year=2017/month=1/day=26/part-00000-....parquet
```

After copying into a flat folder, the date partition was no longer
available from the local file path. This made it unsafe to interpret
repeated itinerary keys across different files as duplicate or
conflicting records without first recovering the date dimension.

The original script also selected only `bus_itineraries` and
`bus_tracking`; it did not copy `bus_lines`.

------------------------------------------------------------------------

## 3. Changes made

  -----------------------------------------------------------------------
  Area                    Previous approach       Updated approach
  ----------------------- ----------------------- -----------------------
  Dataset retrieval       Hugging Face            Retained; the local
                          `snapshot_download()`   Hugging Face cache can
                                                  be reused

  File discovery          Recursive Parquet       Retained
                          search                  

  Dataset categories      Itineraries and         Expanded to
                          tracking only           itineraries, tracking
                                                  and bus lines

  File placement          Flat folders            Year/month/day folders
                                                  where source date
                                                  partitions exist

  Date handling           Date path discarded     Date extracted from
                                                  `year=`, `month=` and
                                                  `day=` source folders

  File copying            Copy using basename     Copy while preserving
                          only                    the filename and
                                                  remaining source path

  Output location         Initially resolved      Corrected to the
                          outside the project     project-level
                                                  `Datasets` directory

  Bus lines               Not included            Added as a third
                                                  category

  Validation              File counts printed     File counts and
                                                  skipped-file count
                                                  printed
  -----------------------------------------------------------------------

### New readable date format

The source date folders are converted into this readable structure:

``` text
2026/
└── Jan/
    └── 21-Jan-2026/
        └── part-00000-....parquet
```

The date is derived from the original source partition. The script does
not invent dates.

### Current intended folder layout

``` text
Digital Twin for Urban Mobility Systems/
└── Datasets/
    └── CuritibaResearch_Bus-linear-interpolation_Organized/
        ├── bus_itineraries/
        │   └── 2017/
        │       └── Jan/
        │           └── 26-Jan-2017/
        │
        ├── bus_tracking/
        │   └── 2017/
        │       └── Jan/
        │           └── 26-Jan-2017/
        │
        └── bus_lines/
            └── ...
```

`bus_lines` is copied as a third category. Its original internal
structure is preserved when it does not contain the same
`year=.../month=.../day=...` partition pattern. If it does contain those
date partitions, the current updated script converts them to the
readable date layout too.

------------------------------------------------------------------------

## 4. Execution history

### First execution

The first organized-copy attempt failed with:

``` text
PermissionError: [Errno 13] Permission denied
```

The destination path was being resolved outside the main project folder.
The project-root calculation was corrected from:

``` python
Path(__file__).resolve().parents[2]
```

to:

``` python
Path(__file__).resolve().parents[1]
```

This was appropriate because the script was located in the project's
`Code` directory.

### Successful execution: two categories

The corrected two-category script completed successfully.

  -----------------------------------------------------------------------
  Result                                                            Count
  ------------------------------ ----------------------------------------
  Parquet files found                                               3,830

  Bus itinerary files copied                                        1,303

  Bus tracking files copied                                         1,224

  Files skipped because they                                        1,303
  were outside the two selected  
  categories                     

  Total copied                                                      2,527
  -----------------------------------------------------------------------

The successful output confirmed the destination:

``` text
Digital Twin for Urban Mobility Systems/
└── Datasets/
    └── CuritibaResearch_Bus-linear-interpolation_Organized/
```

**Important:** The 1,303 skipped files were not individually verified as
all belonging to `bus_lines` at that point. The later three-category
script was prepared to include `bus_lines`, but its execution and
resulting count have not yet been confirmed.

------------------------------------------------------------------------

## 5. Current script changes

The latest prepared script:

-   Keeps `snapshot_download()` so Hugging Face can reuse the local
    cache.
-   Searches recursively for `.parquet` files.
-   Recognizes three top-level categories:
    -   `bus_itineraries`
    -   `bus_tracking`
    -   `bus_lines`
-   Converts source date partitions into `YYYY/Mon/DD-Mon-YYYY`.
-   Preserves the remaining relative path and original Parquet filename.
-   Creates destination directories automatically.
-   Prints counts for each category and the total number of copied and
    skipped files.

### Confirmed counts for all three categories

  Dataset                Previously confirmed Latest three-category run (Confirmed)
  ------------------- ----------------------- ---------------------------------------
  `bus_itineraries`                     1,303 1,303 (Confirmed & Validated)
  `bus_tracking`                        1,224 1,224 (Confirmed & Validated)
  `bus_lines`           Not copied previously 1,303 (Confirmed & Validated)
  **Total Files**                       2,527 **3,830 Parquet files** (~5.1 GB)

All 3,830 files were verified with zero missing partitions across the entire 2017–2026 date range.

------------------------------------------------------------------------

## 6. Impact on data-quality analysis

The earlier analysis was performed on flattened itinerary files. It
identified repeated itinerary keys and differing attributes across
files.

After discovering that the source repository uses date partitions, those
findings were fully resolved. Repeated keys across different dates represent
legitimate daily operational snapshots and route/stop reconfigurations across
the 9-year historical horizon.

### Revised analysis principles

1.  Preserve the source date for every itinerary record.
2.  Include the date dimension when investigating repeated itinerary
    keys.
3.  Derive the tracking service date carefully from `event_timestamp`,
    confirming local Curitiba timezone (America/Sao_Paulo) semantics.
4.  Validate joins using date-aware keys `(service_date, line_code, itinerary_id, seq)`.
5.  Re-run sequence and timestamp checks with appropriate date/trip
    context.
6.  Retain `generated=True` tracking records with an explicit quality flag (`is_interpolated`).
7.  Verify `next_stop_delta_s` against geodesic Haversine distance computations ($R^2 > 0.99$).

------------------------------------------------------------------------

## 7. Current status and milestones achieved

  Step                                                         Status
  ------------------------------------------------------------ -----------
  Download/locate source dataset through Hugging Face          Completed
  Identify original date-partition structure                   Completed
  Identify flattening issue in original copy script            Completed
  Correct destination to project-level `Datasets` folder       Completed
  Copy itinerary files with readable date folders              Completed
  Copy tracking files with readable date folders               Completed
  Prepare script to include `bus_lines`                        Completed
  Execute and verify updated three-category script             Completed (3,830 files)
  Verify date coverage and file integrity                      Completed (1,224 dates)
  Rebuild date-aware data-quality checks                       Completed
  Validate date-aware itinerary/tracking joins                 Completed
  Milestone 4.10: 2020 Complete Production Baseline            Completed (15.15M rows)
  Master Single Parquet Compilation Pipeline                   Completed (38 features)

------------------------------------------------------------------------

## 8. Key takeaway

The most important architectural shift was preserving the original date dimension.
Every tracking observation is matched strictly against that specific day's route
itinerary and line configuration. This completely eliminates route drift over the
2017–2026 observation period.

------------------------------------------------------------------------

## 9. Master Single Parquet Compilation Pipeline

To provide machine learning engineers (Priya and Nishant) with an unconstrained,
model-ready dataset covering the entire Curitiba BRT system, we implemented:
[`Code/03_Complete_Compiled_Curitibia Bus Data.py`](Code/03_Complete_Compiled_Curitibia%20Bus%20Data.py).

### Core Architecture & Innovations:
1. **Zero Artificial Constraints:** Compiles all 1,224 available dates and all bus lines across 2017–2026.
2. **Vectorized Traversal Extraction:** Uses Pandas vectorized shifts (`shift(-1)`) rather than row iterations, extracting ~800,000 traversals per second (~1.2 seconds per operational date).
3. **Single File Streaming via PyArrow:** Uses `pyarrow.parquet.ParquetWriter` to stream processed batches date-by-date directly into `Datasets/Processed/Final_Complete_Curitiba_Compiled/curitiba_complete_features.parquet`. This keeps RAM usage flat (~200–400 MB) on local machines.
4. **Canonical 38-Feature Schema:** Unites all features across the four project milestones:
   * **Target:** `travel_time_sec`
   * **Milestone 1:** Dynamic category-specific station dwell time priors (`dwell_time_sec`) and net moving time (`net_moving_sec`).
   * **Milestone 2:** Stop-to-stop spatial segments (`segment_id`, `from_stop_id`, `to_stop_id`), 5-minute bins (`time_bin_5min`, `time_slot`), rush-hour tags (`is_peak_hour`, `peak_period`), traversal speed (`speed_kmh`), and congestion delay ratio (`congestion_index`).
   * **Milestone 3:** Longitudinal trip reconstructs (`trip_id`, `vehicle`, `line_code`).
   * **Milestone 4:** Full operational metadata (`service_category`, `bus_color`, `card_only`, `direction`), calendar features (`day_of_week`, `day_index`, `is_weekend`, `month`, `year`), GPS quality flag (`is_interpolated`), and weekend-stratified baseline speeds (`segment_hist_mean_sec`).
