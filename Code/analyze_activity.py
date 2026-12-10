import math
import csv
from datetime import datetime, timedelta

# ---------------- SETTINGS ----------------#
INPUT_FILE = "Csv_Files/dummy_data.csv"  # Input CSV file containing the feeding activity data
OUTPUT_FILE = "Csv_Files/flagged_episodes.csv" # Output CSV file to save the flagged episodes
BASELINE_START = "2026-11-18 08:00" # Start time of the baseline period
BASELINE_END = "2026-11-18 10:00" # End time of the baseline period
LOW_ACTIVITY_FACTOR = 0.5 # Factor to determine low activity
MIN_DURATION_MINUTES = 60 # Minimum duration of an episode in minutes
EXPECTED_INTERVAL_MINUTES = 60 # Expected interval between readings in minutes
MAX_MISSING_ROWS = 1  # how many missing readings in a row can be ignored inside an episode
MIN_BASELINE_ROWS = 2  # minimum number of valid baseline rows needed for a horse
TIME_FORMAT = "%Y-%m-%d %H:%M"  #Format for parsing timestamps year-month-day hour:minute



# Reading CSV File
def read_data(filename):
    rows = []

    # Counters for missing or skipped data
    skipped_rows = 0
    missing_scores = 0
    missing_feed = 0
    missing_baseline = 0

    with open(filename, "r", newline="", encoding="utf-8") as file:

        # Read the CSV file and parse the data
        reader = csv.DictReader(file)

        # Check if all required columns are available
        required_columns = [
            "timestamp", "horse_id", "feeding_activity_score",
            "feed_available", "baseline_period"
        ]

        if not reader.fieldnames or not all(
            column in reader.fieldnames for column in required_columns
        ):
            raise ValueError("CSV file is missing required columns.")

        for row in reader:

            # Skip rows with missing timestamp or horse ID
            if not row["timestamp"] or not row["horse_id"]:
                skipped_rows += 1
                continue

            # Handle missing activity scores
            if row["feeding_activity_score"].strip() == "":
                score = None
                missing_scores += 1
            else:
                # Convert activity score into a number
                score = float(row["feeding_activity_score"])

                # Check that the activity score is between 0 and 1
                if not 0 <= score <= 1:
                    raise ValueError("Activity score must be between 0 and 1.")

            # Handle missing feed availability information
            if row["feed_available"].strip() == "":
                feed = None
                missing_feed += 1

            # Accept only true or false as valid values
            elif row["feed_available"].strip().lower() in ["true", "false"]:
                feed = row["feed_available"].strip().lower() == "true"
            else:
                raise ValueError("Invalid feed_available value.")

            # Handle missing baseline period information
            if row["baseline_period"].strip() == "":
                baseline = None
                missing_baseline += 1

            # Accept only true or false as valid values
            elif row["baseline_period"].strip().lower() in ["true", "false"]:
                baseline = row["baseline_period"].strip().lower() == "true"
            else:
                raise ValueError("Invalid baseline_period value.")

            # Convert timestamp and store all values in a dictionary
            rows.append({
                "timestamp": datetime.strptime(
                    row["timestamp"], TIME_FORMAT
                ),
                "horse_id": row["horse_id"],
                "feeding_activity_score": score,
                "feed_available": feed,
                "baseline_period": baseline
            })

    # Print a summary of missing and skipped data
    print("Skipped rows:", skipped_rows)
    print("Missing scores:", missing_scores)
    print("Missing feed values:", missing_feed)
    print("Missing baseline values:", missing_baseline)

    # Return all processed rows
    return rows


# Calculating Baseline
def calculate_baselines(rows):
    baselines = {}
    # Define the baseline period
    start = datetime.strptime(BASELINE_START, TIME_FORMAT)
    end = datetime.strptime(BASELINE_END, TIME_FORMAT)

    for row in rows:
        horse_id = row["horse_id"]
        score = row["feeding_activity_score"]
        timestamp = row["timestamp"]
        # Check if the row belongs to the baseline period
        if row["baseline_period"] == True and start <= timestamp <= end and score is not None:
            if horse_id not in baselines:
                baselines[horse_id] = []
            baselines[horse_id].append(score)
    # Calculate average score for each horse
    for horse_id in list(baselines):
        scores = baselines[horse_id]

        # Not enough valid baseline rows, so the baseline can not be trusted
        if len(scores) < MIN_BASELINE_ROWS:
            print("Not enough baseline data for", horse_id)
            del baselines[horse_id]
            continue

        average = sum(scores) / len(scores)
        baselines[horse_id] = average

    return baselines




# Finding Low Activity Episodes
def find_episodes(rows, baselines):
    flagged_episodes = []

    # Get all horse IDs
    horses = set()
    for row in rows:
        horses.add(row["horse_id"])

    # Check each horse
    for horse in horses:
        if horse not in baselines:
            continue

        # Get records belonging to this horse
        horse_rows = []
        for row in rows:
            if row["horse_id"] == horse:
                horse_rows.append(row)

        # Sorting records by time
        horse_rows.sort(key=lambda row: row["timestamp"])

        # Calculating the low activity threshold
        threshold = baselines[horse] * LOW_ACTIVITY_FACTOR

        current_episode = []
        missing_rows = 0

        # Check each feeding record
        for row in horse_rows:
            score = row["feeding_activity_score"]

            # If feed is known to be unavailable, finish the current episode
            if row["feed_available"] is False:
                if current_episode:
                    save_episode(current_episode, horse, flagged_episodes)
                    current_episode = []

                missing_rows = 0
                continue

            # Handle unknown feed availability
            if row["feed_available"] is None:
                if current_episode:
                    save_episode(current_episode, horse, flagged_episodes)
                    current_episode = []

                missing_rows = 0
                continue

            # Handle missing activity scores
            if score is None:
                missing_rows += 1

                # End the episode if too many readings are missing
                if missing_rows > MAX_MISSING_ROWS:
                    if current_episode:
                        save_episode(current_episode, horse, flagged_episodes)
                        current_episode = []

                continue

            # Reset missing counter when a valid reading is found
            missing_rows = 0

            # Check if the current record indicates low activity
            if score < threshold:
                is_low_activity = True
            else:
                is_low_activity = False

            # If activity is normal, finish the current episode
            if not is_low_activity:
                if current_episode:
                    save_episode(current_episode, horse, flagged_episodes)
                    current_episode = []

                continue

            # Check the time difference
            if current_episode:
                previous_time = current_episode[-1]["timestamp"]
                current_time = row["timestamp"]
                time_gap = current_time - previous_time

                expected_gap = timedelta(
                    minutes=EXPECTED_INTERVAL_MINUTES * (MAX_MISSING_ROWS + 1)
                )

                # If the time gap is too big, start a new episode
                if time_gap > expected_gap:
                    save_episode(
                        current_episode,
                        horse,
                        flagged_episodes
                    )
                    current_episode = []

            # Add current record to episode
            current_episode.append(row)

        # Save the last episode
        if current_episode:
            save_episode(
                current_episode,
                horse,
                flagged_episodes
            )

    return flagged_episodes



# Saving Flagged Episodes
def save_episode(episode, horse, flagged_episodes):
    # Get the starting time
    start_time = episode[0]["timestamp"]
    # Get the ending time
    end_time = episode[-1]["timestamp"]

    # Calculate duration in minutes
    time_difference = end_time - start_time
    duration_minutes = time_difference.total_seconds() / 60

    # Check if duration is long enough
    if duration_minutes >= MIN_DURATION_MINUTES:

        # Save the episode
        flagged_episodes.append({
            "horse_id": horse,
            "start": start_time.strftime(TIME_FORMAT),
            "end": end_time.strftime(TIME_FORMAT),
            "duration_minutes": int(duration_minutes),
            "reason": "Low activity while feed was available"
        })

# Saving results to CSV File
def save_results(episodes, filename):
    columns = ["horse_id", "start", "end", "duration_minutes", "reason"]
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(episodes)


# Main Function
def main():

    # Read input data
    rows = read_data(INPUT_FILE)
    # Calculate normal activity for each horse
    baselines = calculate_baselines(rows)
    # Find unusual inactivity
    episodes = find_episodes(rows, baselines)

    # Display normal activity values
    print("Individual baseline values:")
    for horse, baseline in baselines.items():
        print(horse, ":", round(baseline, 2))

    # Display unusual inactivity
    print("\nFlagged episodes:")
    if len(episodes) == 0:
        print("No unusual inactivity detected.")
    else:
        for episode in episodes:
            print(episode)

    # Save results
    save_results(episodes, OUTPUT_FILE)
    print("\nResults saved to:", OUTPUT_FILE)


# Run the program
if __name__ == "__main__":
    main()
