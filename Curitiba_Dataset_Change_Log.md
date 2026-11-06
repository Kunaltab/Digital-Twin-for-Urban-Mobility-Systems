# Curitiba Bus Dataset --- Work Log and Change History

**Project:** Digital Twin for Urban Mobility Systems\
**Dataset:** `curitibaresearch/bus-linear-interpolation`\
**Status:** Dataset reorganization completed for `bus_itineraries` and
`bus_tracking`; updated three-category script prepared but not yet
executed.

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

### Expected counts --- not yet verified for all three categories

  Dataset                Previously confirmed Latest three-category run
  ------------------- ----------------------- ---------------------------
  `bus_itineraries`                     1,303 Not yet run/verified
  `bus_tracking`                        1,224 Not yet run/verified
  `bus_lines`           Not copied previously Not yet run/verified

Do not treat an expected `bus_lines` count as confirmed until the
updated script has run and its output has been checked.

------------------------------------------------------------------------

## 6. Impact on data-quality analysis

The earlier analysis was performed on flattened itinerary files. It
identified repeated itinerary keys and differing attributes across
files.

After discovering that the source repository uses date partitions, those
findings must be re-evaluated. Repeated keys across different dates may
represent daily snapshots or changes in route/stop configuration rather
than accidental duplicates.

### Revised analysis principles

1.  Preserve the source date for every itinerary record.
2.  Include the date dimension when investigating repeated itinerary
    keys.
3.  Derive the tracking service date carefully from `event_timestamp`,
    after confirming its timezone semantics.
4.  Validate candidate joins using date-aware keys.
5.  Re-run sequence and timestamp checks with appropriate date/trip
    context.
6.  Do not delete `generated=True` tracking records without a documented
    reason.
7.  Do not assume `next_stop_delta_s` is a time value or rename it as a
    distance field until its meaning is confirmed from source
    documentation.

The previous duplicate and conflict findings are therefore provisional,
not confirmed data corruption.

------------------------------------------------------------------------

## 7. Current status and next steps

  Step                                                     Status
  -------------------------------------------------------- -----------
  Download/locate source dataset through Hugging Face      Completed
  Identify original date-partition structure               Completed
  Identify flattening issue in original copy script        Completed
  Correct destination to project-level `Datasets` folder   Completed
  Copy itinerary files with readable date folders          Completed
  Copy tracking files with readable date folders           Completed
  Prepare script to include `bus_lines`                    Completed
  Execute and verify updated three-category script         Pending
  Verify date coverage and file integrity                  Pending
  Rebuild date-aware data-quality checks                   Pending
  Validate date-aware itinerary/tracking joins             Pending

### Immediate next action

Run the latest three-category organization script and verify its final
counts. Then validate the folder structure and date coverage before
restarting data-quality analysis.

**Do not delete the old flattened dataset yet.** Keep it until the newly
organized dataset has been validated.

------------------------------------------------------------------------

## 8. Key takeaway

The most important change is not just the folder naming. It is the
preservation of the original date dimension.

The revised structure gives the project a better foundation for
investigating itinerary changes over time, matching bus tracking
observations with the appropriate itinerary snapshot, and building a
reliable urban mobility analysis pipeline.
