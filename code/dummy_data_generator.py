#Generate dummy data for testing the analysis script

import csv
import random
from datetime import datetime, timedelta

# ---- Settings---------#
OUTPUT_FILE = "dummy_data.csv"
START = datetime(2026, 11, 18, 8, 0)
INTERVAL_MIN = 60               # minutes between readings (you can change this to 30 or 15 for more frequent readings)
N_SLOTS = 50                    # time slots  rows = N_SLOTS * len(HORSES)
BASELINE_SLOTS = 3              # first N slots are baseline_period = true
TS_FORMAT = "%Y-%m-%d %H:%M"    # Time format for CSV output
SEED = 42                       # random seed for reproducibility
MISSING_RATE = 0.05             # chance that a value is left empty (missing) in the CSV
MISSING_SEED = 4                # separate seed so missing values do not change the scores


HORSES = {
    "Horse_A": {
        "mean": 0.74, "sd": 0.06, "low": (0.10, 0.15), # mean, standard deviation, low activity range
        "no_feed": (4, 8),        # no feed period (10:00 - 11:30) (recovers one slot later)
        "low_activity": (4, 8),   #low activity period (10:00 - 11:30) (recovers one slot later)
    },
    "Horse_B": {
        "mean": 0.83, "sd": 0.07, "low": (0.15, 0.22), # mean, standard deviation, low activity range
        "no_feed": None,          # no feed period (None means feed is always available)
        "low_activity": (4, 9),   # 10:00 - 12:00 (recovers one slot later)
    },
    "Horse_C": {
        "mean": 0.78, "sd": 0.06, "low": (0.10, 0.18), # mean, standard deviation, low activity range
        "no_feed": None,          # no feed period (None means feed is always available)
        "low_activity": (15, 19), # 17:00 - 20:00 (recovers one slot later)
    },
    "Horse_D": {
        "mean": 0.70, "sd": 0.05, "low": (0.08, 0.16), # mean, standard deviation, low activity range
        "no_feed": None,          # no feed period (None means feed is always available)
        "low_activity": (28, 32), # 00:00 - 04:00 (recovers one slot later)
    },
}

#in_range function to check if a slot is within a given time window
def in_range(slot, window):
    if window is None:
        return False
    start = window[0]
    end = window[1]
    if slot >= start and slot < end:
        return True
    else:
        return False

#make_score function to generate a feeding activity score based on the slot and horse configuration
def make_score(slot, cfg):
    # Check if the slot is in the low activity period
    if in_range(slot, cfg["low_activity"]):
        # Generate a random score between low_min and low_max
        low_min = cfg["low"][0]
        low_max = cfg["low"][1]
        score = random.uniform(low_min, low_max)
    else:
        # Generate a random score using average and standard deviation
        average = cfg["mean"]
        standard_deviation = cfg["sd"]
        score = random.gauss(average, standard_deviation)
    # Keep score between 0 and 1
    if score < 0:
        score = 0
    if score > 1:
        score = 1
    # Round score to 2 decimal places
    score = round(score, 2)
    return score

#generate_rows function to create the dummy data rows based on the settings and horse configurations
def generate_rows():
    # Creating an empty list
    rows = []
    # Separate random generator used only for missing values
    missing_random = random.Random(MISSING_SEED)
    # Looping through every time slot
    for slot in range(N_SLOTS):
        # Calculating current time
        minutes = INTERVAL_MIN * slot
        current_time = START + timedelta(minutes=minutes)
        # Checking whether this is a baseline period
        if slot < BASELINE_SLOTS:
            baseline = True
        else:
            baseline = False
        # Looping through every horse
        for horse_id, settings in HORSES.items():
            # Checking whether the horse can be fed
            if in_range(slot, settings["no_feed"]):
                feed = False
            else:
                feed = True
            # Generating the horse's score
            score = make_score(slot, settings)
            # Formatting the values
            formatted_time = current_time.strftime(TS_FORMAT)
            formatted_score = f"{score:.2f}"
            formatted_feed = str(feed).lower()
            formatted_baseline = str(baseline).lower()

            # Randomly leave some Missing Values
            if missing_random.random() < MISSING_RATE:
                formatted_score = ""
            if missing_random.random() < MISSING_RATE:
                formatted_feed = ""
            if missing_random.random() < MISSING_RATE:
                formatted_baseline = ""

            # Creating one row
            row = [formatted_time,horse_id,formatted_score,formatted_feed,formatted_baseline]
            # Adding the row to the main list
            rows.append(row)
    # Returning all generated rows
    return rows

def main():
    # Set random seed
    random.seed(SEED)
    # Generate all horse data
    all_rows = generate_rows()
    # Open the CSV file
    with open(OUTPUT_FILE, "w", newline="") as file:
        # Create CSV writer
        csv_writer = csv.writer(file)
        # Write column headings
        csv_writer.writerow([
            "timestamp",
            "horse_id",
            "feeding_activity_score",
            "feed_available",
            "baseline_period"
        ])
        # Write all horse data
        csv_writer.writerows(all_rows)

    # Display confirmation
    total_rows = len(all_rows)
    print("CSV file created successfully!")
    print("Total rows:", total_rows)
    print("File name:", OUTPUT_FILE)

if __name__ == "__main__":
    main()