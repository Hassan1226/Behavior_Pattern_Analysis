# Tests for analyze_activity.py
# Run with:  pytest test_analyze_activity.py

import os
from datetime import datetime, timedelta

import analyze_activity


# ---------------- HELPER FUNCTIONS ----------------#

# Creating one row in the same format that read_data() returns
def make_row(horse, time_text, score, feed=True, baseline=False):
    row = {
        "timestamp": datetime.strptime(time_text, analyze_activity.TIME_FORMAT),
        "horse_id": horse,
        "feeding_activity_score": score,
        "feed_available": feed,
        "baseline_period": baseline
    }
    return row


# Creating one row per hour for a horse, using a list of scores
def make_rows(horse, start_text, scores, feed=True):
    rows = []
    start = datetime.strptime(start_text, analyze_activity.TIME_FORMAT)
    for i in range(len(scores)):
        row = {
            "timestamp": start + timedelta(minutes=60 * i),
            "horse_id": horse,
            "feeding_activity_score": scores[i],
            "feed_available": feed,
            "baseline_period": False
        }
        rows.append(row)
    return rows


# Writing a small CSV file for the read_data tests
def write_test_csv(filename, lines):
    with open(filename, "w", encoding="utf-8") as file:
        file.write("timestamp,horse_id,feeding_activity_score,feed_available,baseline_period\n")
        for line in lines:
            file.write(line + "\n")


# ---------------- TESTS FOR read_data ----------------#

# Reading a normal row from the CSV file
def test_read_row():
    write_test_csv("test_input.csv", ["2026-11-18 08:00,Horse_A,0.75,true,true"])
    rows = analyze_activity.read_data("test_input.csv")
    os.remove("test_input.csv")

    assert len(rows) == 1
    assert rows[0]["timestamp"] == datetime(2026, 11, 18, 8, 0)
    assert rows[0]["feeding_activity_score"] == 0.75
    assert rows[0]["feed_available"] == True
    assert rows[0]["baseline_period"] == True


# Empty values in the CSV should become None
def test_read_missing():
    write_test_csv("test_input.csv", ["2026-11-18 08:00,Horse_A,,,"])
    rows = analyze_activity.read_data("test_input.csv")
    os.remove("test_input.csv")

    # Empty values should become None
    assert rows[0]["feeding_activity_score"] is None
    assert rows[0]["feed_available"] is None
    assert rows[0]["baseline_period"] is None


# Rows without a timestamp or horse_id should be skipped
def test_read_skip():
    lines = [
        ",Horse_A,0.5,true,false",
        "2026-11-18 08:00,,0.5,true,false",
        "2026-11-18 09:00,Horse_A,0.5,true,false"
    ]
    write_test_csv("test_input.csv", lines)
    rows = analyze_activity.read_data("test_input.csv")
    os.remove("test_input.csv")

    # Only the last line is complete
    assert len(rows) == 1


# ---------------- TESTS FOR calculate_baselines ----------------#

# Baseline should be the average of the scores
def test_baseline_avg():
    rows = [
        make_row("Horse_A", "2026-11-18 08:00", 0.8, True, True),
        make_row("Horse_A", "2026-11-18 09:00", 0.6, True, True)
    ]
    baselines = analyze_activity.calculate_baselines(rows)
    assert round(baselines["Horse_A"], 2) == 0.7


# Every horse should get its own baseline
def test_baseline_horses():
    rows = [
        make_row("Horse_A", "2026-11-18 08:00", 0.8, True, True),
        make_row("Horse_A", "2026-11-18 09:00", 0.8, True, True),
        make_row("Horse_B", "2026-11-18 08:00", 0.4, True, True),
        make_row("Horse_B", "2026-11-18 09:00", 0.4, True, True)
    ]
    baselines = analyze_activity.calculate_baselines(rows)
    assert round(baselines["Horse_A"], 2) == 0.8
    assert round(baselines["Horse_B"], 2) == 0.4


# Rows outside the baseline time window should not count
def test_baseline_window():
    rows = [
        make_row("Horse_A", "2026-11-18 08:00", 0.8, True, True),
        make_row("Horse_A", "2026-11-18 09:00", 0.8, True, True),
        # 10:00 is included in the baseline window
        make_row("Horse_A", "2026-11-18 10:00", 0.1, True, True),
        # 11:00 is outside the baseline window
        make_row("Horse_A", "2026-11-18 11:00", 0.9, True, True)
    ]
    baselines = analyze_activity.calculate_baselines(rows)
    # 0.57 is the average of the baseline scores (0.8, 0.8, 0.1) within the window (08:00 - 10:00)
    assert round(baselines["Horse_A"], 2) == 0.57


# Missing scores should not count in the baseline
def test_baseline_none():
    rows = [
        make_row("Horse_A", "2026-11-18 08:00", 0.8, True, True),
        make_row("Horse_A", "2026-11-18 08:30", None, True, True),
        make_row("Horse_A", "2026-11-18 09:00", 0.6, True, True)
    ]
    baselines = analyze_activity.calculate_baselines(rows)
    assert round(baselines["Horse_A"], 2) == 0.7


# Baseline should be removed if there are too few rows
def test_baseline_few():
    # Only one valid row, but MIN_BASELINE_ROWS is 2
    rows = [make_row("Horse_A", "2026-11-18 08:00", 0.8, True, True)]
    baselines = analyze_activity.calculate_baselines(rows)
    assert "Horse_A" not in baselines


# ---------------- TESTS FOR find_episodes ----------------#

# Horse_A baseline is 0.8, so the low activity threshold is 0.4
baselines = {"Horse_A": 0.8}


# A long enough low activity period should be flagged
def test_episode_found():
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.8, 0.1, 0.1, 0.1, 0.8])
    episodes = analyze_activity.find_episodes(rows, baselines)

    assert len(episodes) == 1
    assert episodes[0]["start"] == "2026-11-18 11:00"
    assert episodes[0]["end"] == "2026-11-18 13:00"
    assert episodes[0]["duration_minutes"] == 120


# Normal activity should not be flagged
def test_episode_normal():
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.8, 0.7, 0.9, 0.8])
    episodes = analyze_activity.find_episodes(rows, baselines)
    assert len(episodes) == 0


# An episode shorter than the minimum duration should not be flagged
def test_episode_short():
    # One low reading is only 0 minutes long
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.8, 0.1, 0.8])
    episodes = analyze_activity.find_episodes(rows, baselines)
    assert len(episodes) == 0


# Low activity without feed should not be flagged
def test_episode_nofeed():
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.1, 0.1, 0.1, 0.1], feed=False)
    episodes = analyze_activity.find_episodes(rows, baselines)
    assert len(episodes) == 0


# A horse without a baseline should be skipped
def test_episode_nobase():
    rows = make_rows("Horse_X", "2026-11-18 10:00", [0.1, 0.1, 0.1])
    episodes = analyze_activity.find_episodes(rows, baselines)
    assert len(episodes) == 0


# One missing reading inside an episode should be ignored
def test_gap_one():
    # MAX_MISSING_ROWS is 1, so one missing reading is ignored
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.1, None, 0.1, 0.1])
    episodes = analyze_activity.find_episodes(rows, baselines)

    assert len(episodes) == 1
    assert episodes[0]["duration_minutes"] == 180


# Two missing readings in a row should split the episode in two
def test_gap_two():
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.1, 0.1, None, None, 0.1, 0.1])
    episodes = analyze_activity.find_episodes(rows, baselines)

    assert len(episodes) == 2
    assert episodes[0]["end"] == "2026-11-18 11:00"
    assert episodes[1]["start"] == "2026-11-18 14:00"


# A normal reading should end the current episode
def test_episode_end():
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.1, 0.1, 0.8, 0.1, 0.1])
    episodes = analyze_activity.find_episodes(rows, baselines)
    assert len(episodes) == 2


# Rows in the wrong time order should still work
def test_unsorted():
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.1, 0.1, 0.1])
    rows.reverse()
    episodes = analyze_activity.find_episodes(rows, baselines)

    assert len(episodes) == 1
    assert episodes[0]["start"] == "2026-11-18 10:00"


# Every horse should use its own threshold
def test_threshold():
    # Same scores for both horses, but Horse_B has a much lower baseline
    two_baselines = {"Horse_A": 0.8, "Horse_B": 0.2}
    rows = make_rows("Horse_A", "2026-11-18 10:00", [0.3, 0.3, 0.3])
    rows = rows + make_rows("Horse_B", "2026-11-18 10:00", [0.3, 0.3, 0.3])
    episodes = analyze_activity.find_episodes(rows, two_baselines)

    # Only Horse_A is below its threshold (0.4), Horse_B threshold is 0.1
    assert len(episodes) == 1
    assert episodes[0]["horse_id"] == "Horse_A"


# ---------------- TESTS FOR save_episode ----------------#

# An episode that is long enough should be saved
def test_save_long():
    episode = make_rows("Horse_A", "2026-11-18 10:00", [0.1, 0.1])
    flagged_episodes = []
    analyze_activity.save_episode(episode, "Horse_A", flagged_episodes)

    assert len(flagged_episodes) == 1
    assert flagged_episodes[0]["duration_minutes"] == 60


# An episode that is too short should not be saved
def test_save_short():
    episode = make_rows("Horse_A", "2026-11-18 10:00", [0.1])
    flagged_episodes = []
    analyze_activity.save_episode(episode, "Horse_A", flagged_episodes)

    assert len(flagged_episodes) == 0


# ---------------- TESTS FOR save_results ----------------#

# The output CSV should have a header and the episode rows
def test_csv_output():
    episodes = [{
        "horse_id": "Horse_A",
        "start": "2026-11-18 10:00",
        "end": "2026-11-18 12:00",
        "duration_minutes": 120,
        "reason": "Low activity while feed was available"
    }]
    analyze_activity.save_results(episodes, "test_output.csv")

    with open("test_output.csv", "r", encoding="utf-8") as file:
        lines = file.read().strip().splitlines()
    os.remove("test_output.csv")

    assert lines[0] == "horse_id,start,end,duration_minutes,reason"
    assert len(lines) == 2
    assert lines[1].startswith("Horse_A,2026-11-18 10:00")
