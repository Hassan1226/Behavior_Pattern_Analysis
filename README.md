# Context-Aware Behaviour Pattern Analysis

A lightweight Python-based tool for identifying unusual drops in horses' feeding-related activity by comparing each horse's behaviour against its individual baseline.

The system considers feed availability and handles missing sensor readings to avoid interpreting incomplete information as confirmed inactivity.

---

## 1. Project Overview

Horses can have different normal feeding-related activity patterns. Therefore, applying the same activity threshold to every horse may lead to misleading results.

This project uses an individual baseline for each horse to identify unusual drops in feeding-related activity.

The program analyses activity scores over time and flags prolonged periods of unusually low activity, but only when feed availability is confirmed.

The main objective is to demonstrate how individual behaviour patterns and environmental context can be combined to identify potentially unusual situations.

**Important:** This project is a software prototype for behaviour pattern analysis. It does not diagnose health conditions or replace professional animal observation.

---

## 2. Project Structure

```text
Behavior_Pattern_Analysis/
│
├── Code/
│   ├── analyze_activity.py
│   ├── dummy_data_generator.py
│   ├── plot.py
│   ├── delete_csv.py
│   └── test_analyze_activity.py
│
├── Csv_Files/
│   ├── dummy_data.csv
│   └── flagged_episodes.csv
│
├── Diagrams/
│   ├── Basic_Flow_Diagram.png
│   ├── Detailed_flow_diagram.png
│   └── missing_data_flow.png
│
├── Test/
│   └── test_report.html
│
├── Plots/
│   └── activity_plot.png
│
├── .gitignore
├── requirement.txt
└── README.md

```

### Main Components

| File or Folder | Description |
|---|---|
| `analyze_activity.py` | Main analysis script. Calculates individual baselines and identifies low-activity episodes. |
| `dummy_data_generator.py` | Generates synthetic feeding activity data for testing and demonstration. |
| `plot.py` | Creates visual plots of feeding activity and flagged periods. |
| `delete_csv.py` | Utility script for cleaning up generated CSV files. |
| `Csv_Files/` | Contains the input dataset and generated analysis results. |
| `Diagrams/` | Contains flow diagrams explaining the detection process. |
| `Test/` | Contains automated tests and an HTML test report. |
| `Plots/` | Stores generated activity visualizations. |

---

## 3. Requirements and Installation

### Requirements

- Python 3
- Packages listed in `Requirement.txt`

Install the required packages using:

```bash
pip install -r Requirement.txt
```

Make sure that the command is executed from the project's root directory.

---

## 4. Quick Start

Follow these steps to run the project.

### Step 1: Generate Synthetic Data (Optional)

To create a demonstration dataset, execute:

```bash
python Code/dummy_data_generator.py
```

The generated dataset can be used as input for the analysis.

### Step 2: Run the Analysis

Execute the main Python script:

```bash
python Code/analyze_activity.py
```

The program reads the input CSV file, calculates individual baselines, analyses activity patterns, and generates a report of qualifying episodes.

The input and output file paths are configured in the main script.

### Step 3: Visualize the Results (Optional)

To generate an activity plot, execute:

```bash
python Code/plot.py
```

The plot provides a visual representation of activity scores and highlighted low-activity periods.

### Step 4: Run Automated Tests

Execute the test suite:

```bash
pytest Code/Test_analyize_activity.py
```

The tests check the analysis functions and verify expected behaviour.

If the test file is renamed to `test_analyze_activity.py`, use that filename in the command instead.

### Step 5: Generate an HTML Test Report (Optional)

```bash
cd Code
pytest Test_analyize_activity.py --html=Test/test_report.html --self-contained-html
```

This generates an HTML report showing which tests passed or failed.

The `pytest-html` package must be installed for this feature.

### Step 6: Clean Up Generated CSV Files (Optional)

```bash
python Code/delete_csv.py
```

This utility can remove CSV files from its configured target directory. Check the target directory before running it to avoid deleting input data that you want to keep.

---

## 5. How the System Works

The analysis follows four main stages.

### 5.1 Individual Baseline Calculation

The program calculates an average feeding activity score for each horse.

Only valid observations that:

- Are marked with `baseline_period = true`.
- Fall within the configured baseline time window.
- Contain a valid activity score.

are used.

At least two valid baseline readings are required for each horse.

This creates an individual reference level rather than applying one universal activity value to all horses.

### 5.2 Low-Activity Threshold

The program calculates a threshold based on 50% of each horse's individual baseline.

For example:

| Horse | Individual Baseline | Low-Activity Threshold |
|---|---:|---:|
| Horse A | 0.80 | 0.40 |
| Horse B | 0.60 | 0.30 |

If Horse A records an activity score below 0.40, it is considered low relative to its baseline.

The same comparison is performed independently for every horse.

### 5.3 Context-Aware Episode Detection

A low activity score alone is not sufficient to trigger an episode.

The program also checks whether feed is available.

An episode can be recorded when:

- Activity is below the horse's individual threshold.
- Feed availability is explicitly confirmed as `true`.
- The low-activity observations span at least 60 minutes.

If feed is unavailable or its availability is unknown, the current episode is ended.

### 5.4 Episode Reporting

When an episode ends, the program calculates its duration using the first and last low-activity observation timestamps.

Episodes meeting the minimum duration requirement are saved in the output CSV file.

---

## 6. Missing Data Handling

Missing sensor information must not automatically be interpreted as zero activity.

The program distinguishes between missing activity scores and missing feed-availability information.

| Situation | Program Behaviour |
|---|---|
| Activity score is missing | One consecutive missing activity reading can be tolerated. |
| More than one consecutive activity score is missing | The current episode is ended. |
| Feed availability is `false` | The current episode is ended. |
| Feed availability is unknown or blank | The current episode is ended. |
| Activity is normal | The current episode is ended. |

The program also checks the time gap between consecutive low-activity observations.

With the current configuration, the maximum permitted gap is 120 minutes.

This approach helps prevent incomplete or uncertain information from being treated as confirmed low activity while feed is available.

---

## 7. Input Data

The program reads observations from a CSV file.

The expected columns are:

| Column | Description |
|---|---|
| `timestamp` | Date and time of the observation. |
| `horse_id` | Unique identifier for each horse. |
| `feeding_activity_score` | Activity score between 0 and 1. |
| `feed_available` | Indicates whether feed is available (`true` or `false`). |
| `baseline_period` | Indicates whether the observation belongs to the baseline period. |

### Example Input

```csv
timestamp,horse_id,feeding_activity_score,feed_available,baseline_period
2026-11-18 08:00,Horse_A,0.80,true,true
2026-11-18 09:00,Horse_A,0.76,true,true
2026-11-18 10:00,Horse_A,0.30,true,false
2026-11-18 11:00,Horse_A,0.25,true,false
```

The example is fictional and provided only to demonstrate the expected data format.

---

## 8. Output

The analysis generates:

`Csv_Files/flagged_episodes.csv`

The output contains the detected episodes and their relevant information.

| Output Column | Description |
|---|---|
| `horse_id` | Identifier of the horse. |
| `start_time` | Beginning of the detected episode. |
| `end_time` | End of the detected episode. |
| `duration_minutes` | Duration between the first and last low-activity observations. |
| `reason` | Explanation for the flagged episode. |

### Example Output

```csv
horse_id,start_time,end_time,duration_minutes,reason
Horse_A,2026-11-18 10:00,2026-11-18 11:00,60,Low activity while feed was available
```

This is an illustrative example, not a real observation.

If no episode meets the configured conditions, no qualifying episode is reported.

---

## 9. Visualizations and Flow Diagrams

The repository includes diagrams and plots to make the analysis easier to understand.

### Activity Plot

![Activity Plot](Plots/activity_plot.png)

Shows feeding activity scores over time and highlights relevant low-activity periods.

### Basic Flow Diagram

![Basic Flow Diagram](Diagrams/Basic_Flow_Diagram.png)

Provides a high-level overview of the analysis pipeline.

### Detailed Flow Diagram

![Detailed Flow Diagram](Diagrams/Detailed_flow_diagram.png)

Illustrates the baseline calculation, threshold comparison, and episode detection process.

### Missing Data Flow

![Missing Data Flow](Diagrams/missing_data_flow.png)

Explains how missing activity scores and uncertain feed availability are handled.

---

## 10. Configuration

The main settings are defined in `Code/analyze_activity.py`.

| Parameter | Default Value | Description |
|---|---|---|
| `INPUT_FILE` | `Csv_Files/dummy_data.csv` | Input dataset path. |
| `OUTPUT_FILE` | `Csv_Files/flagged_episodes.csv` | Output report path. |
| `BASELINE_START` | `2026-11-18 08:00` | Start of the baseline period. |
| `BASELINE_END` | `2026-11-18 10:00` | End of the baseline period. |
| `LOW_ACTIVITY_FACTOR` | `0.5` | Activity threshold as a fraction of the baseline. |
| `MIN_DURATION_MINUTES` | `60` | Minimum episode duration. |
| `EXPECTED_INTERVAL_MINUTES` | `60` | Expected interval between observations. |
| `MAX_MISSING_ROWS` | `1` | Maximum consecutive missing activity readings tolerated. |
| `MIN_BASELINE_ROWS` | `2` | Minimum valid baseline readings per horse. |

These values can be adjusted depending on the dataset and analysis requirements.

---

## 11. Testing and Synthetic Data

The project uses synthetic datasets to demonstrate different behaviour scenarios.
These may include:
## Synthetic Data and Testing
The project uses synthetic datasets to demonstrate different behaviour scenarios.
These may include:

- Normal variations in feeding-related activity.
- Low activity while feed is unavailable.
- Low activity while feed is available.
- Short low activity periods that are too brief to be flagged.
- Missing activity readings and incomplete data rows.
- Different individual baselines for multiple horses.

Synthetic data allows the detection logic to be tested under controlled conditions.
The results demonstrate whether the program follows its configured rules. They do not establish real-world detection accuracy.

Automated tests are included to check the main parts of the program: reading the data, calculating baselines, finding low activity episodes, and saving the results. Each test checks that the expected result is produced for the scenarios above.

---

## 12. Limitations and Disclaimer

This project is a prototype for analysing feeding-related behaviour patterns.

Important limitations include:

- The activity scores are supplied as input; the program does not directly measure horse behaviour.
- The individual baseline depends on the quality and representativeness of the selected observations.
- The detection rules use configurable thresholds and time intervals.
- The reported duration is calculated from observation timestamps, not from continuous sensor measurements.
- The program cannot independently verify whether feed is physically available.
- A flagged episode does not establish the cause of low activity.
- The system is not a veterinary diagnostic tool or a validated health-monitoring system.
- The analysis depends on the quality and completeness of the supplied CSV data.

All thresholds, intervals, and synthetic datasets are used for software demonstration purposes.

The results should be interpreted as indicators for further human observation, not as medical conclusions.

---

## 13. Project Goal

The main goal of this project is to demonstrate how individual behaviour baselines and environmental context can be combined to identify potentially unusual feeding-related activity patterns.

Instead of assuming that every horse behaves in the same way, the system considers each horse individually and evaluates activity in relation to feed availability.

**The key principle is simple: what is unusual for one horse may be normal for another.**
