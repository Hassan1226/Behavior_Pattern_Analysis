# Behaviour Pattern Analysis

A lightweight Python tool for detecting unusual drops in horse feeding activity relative to each individual's baseline, while accounting for feed availability and missing sensor readings.

---

## Project Structure

```text
Behaviour_Pattern_analysis/
├── Code/
│   ├── analyze_activity.py       # Main script: computes baselines, handles missing values, and flags low-activity episodes
│   ├── dummy_data_generator.py   # Generates synthetic feeding activity datasets with configurable noise and gaps
|   ├── plot.py                   # A small plot of the activity score with highlighted periods
│   └── delete_csv.py             # Utility script to remove .csv files for quick workspace cleanup
├── Csv_Files/
│   ├── dummy_data.csv            # Sample synthetic input dataset
│   └── flagged_episodes.csv      # Output report of detected low-activity episodes
├── Diagrams/
│   ├── Basic_Flow_Diagram.png        # High-level overview of the detection pipeline
│   ├── Detailed_flow_diagram.png     # Step-by-step logic for baseline, threshold, and episode tracking
│   └── missing_data_flow.png         # Decision flow for handling missing or incomplete sensor readings
├── Test/
│   ├── Test_analyize_activity.py     # Test-Run for the code
│   └── test_report.html              # Html-Test Report for the runned tests
├── Plots/
│   └── activity_plot.png             # Activity plots of diifferent feeding activities of the horses with flagged activity score 
├── .gitignore
├── Requirement.txt
└── README.md
```

---

## Quick Start

Requires **Python 3** and the packages listed in requirement.txt.

1. **Download Requirement.txt**:
   ```bash
   pip install -r requirement.txt
   ```

2. **Generate synthetic test data** (optional):
   ```bash
   python Code/dummy_data_generator.py
   ```

3. **Run the activity analysis**:
   ```bash
   python Code/analyze_activity.py
   ```
   *(Note: Ensure `INPUT_FILE` and `OUTPUT_FILE` paths in the scripts point to `Csv_Files/` if running from the root directory.)*

4. **Additionl Feature of Plotting Values**:
   ```bash
   python Code/plot.py  
   ```
   A small plot of the activity score with highlighted periods such as feeding activities with flagged low activity episodes.
   
4. **Running Py-Test**:
   ```bash
   pytest Test/test_analyze_activity.py     
   ```
   Automatically checks whether the functions in analyze_activity.py work correctly and produce the expected results.

5. **Pytest html Report** (optional):
   ```bash
   pytest test_analyze_activity.py --html=test_report.html --self-contained-html
   ```
   Runs our `py-tests` and generates a self-contained HTML report showing which tests passed or failed.

6. **Clean up generated CSV files** (optional):
   ```bash
   python Code/delete_csv.py
   ```
   Removes all `.csv` files in the target directory so you can easily reset between test runs.

---

## How It Works

1. **Baseline Calculation:** Averages `feeding_activity_score` per horse across valid rows marked `baseline_period=true` within the baseline window (`08:00` – `10:00`), requiring at least `2` valid readings.
2. **Thresholding:** Sets each horse's low-activity threshold to **50%** (`LOW_ACTIVITY_FACTOR = 0.5`) of its individual baseline average.
3. **Episode Detection:** Flags consecutive readings below the threshold **only when feed is available** (`feed_available=true`) and the episode lasts at least **60 minutes** (`MIN_DURATION_MINUTES`).
4. **Missing Data Handling:** Skips rows missing `timestamp` or `horse_id`. Inside an active episode, up to `1` consecutive missing score/feed reading is tolerated without breaking the episode, provided the time gap stays within `120` minutes (`EXPECTED_INTERVAL_MINUTES * (MAX_MISSING_ROWS + 1)`).

---

## Flow Diagrams And Plot

### Activity Plot
![Activity Plot](Plots/activity_plot.png)

### Basic Flow Diagram
![Basic Flow Diagram](Diagrams/Basic_Flow_Diagram.png)

### Detailed Flow Diagram
![Detailed Flow Diagram](Diagrams/Detailed_flow_diagram.png)

### Missing Data Handling Flow
![Missing Data Flow](Diagrams/missing_data_flow.png)

---

## Configuration (`Code/analyze_activity.py`)

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `INPUT_FILE` | `"Csv_Files/dummy_data.csv"` | Path to input CSV dataset |
| `OUTPUT_FILE` | `"Csv_Files/flagged_episodes.csv"` | Path to output CSV results |
| `BASELINE_START` / `BASELINE_END` | `"2026-11-18 08:00"` – `"10:00"` | Time window used to compute individual baselines |
| `LOW_ACTIVITY_FACTOR` | `0.5` | Fraction of baseline below which activity is considered low |
| `MIN_DURATION_MINUTES` | `60` | Minimum episode duration required to flag an episode |
| `EXPECTED_INTERVAL_MINUTES` | `60` | Expected sampling interval between readings |
| `MAX_MISSING_ROWS` | `1` | Max consecutive missing rows tolerated inside an active episode |
| `MIN_BASELINE_ROWS` | `2` | Minimum valid baseline readings required per horse |

---

## Disclaimer

All thresholds, intervals, and synthetic datasets in this repository are invented for software demonstration purposes. This tool is not a validated feeding detector, health classifier, or veterinary diagnostic system.
