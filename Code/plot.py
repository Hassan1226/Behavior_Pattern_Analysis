import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datetime import datetime
import sys
sys.path.append("Plots")
import analyze_activity as aa


PLOT_FILE = "Plots/activity_plot.png"


def main():
    # Read the data, calculate baselines, and find episodes
    rows = aa.read_data(aa.INPUT_FILE)
    # Calculate baselines and find episodes
    baselines = aa.calculate_baselines(rows)
    # Find low activity episodes
    episodes = aa.find_episodes(rows, baselines)
    #sort the episodes by horse and start time
    episodes.sort(key=lambda ep: (ep["horse_id"], ep["start"]))
    horses = sorted(set(row["horse_id"] for row in rows))
    fig, axes = plt.subplots(
        len(horses), 1,
        figsize=(12, 2.6 * len(horses)),
        sharex=True
    )
    # If there is only one horse, axes will not be a list, so we need to make it a list for consistency
    if len(horses) == 1:
        axes = [axes]
    # Loop through each horse and plot their activity scores
    for ax, horse in zip(axes, horses):
        # Get the data for the current horse
        horse_rows = [r for r in rows if r["horse_id"] == horse]
        horse_rows.sort(key=lambda r: r["timestamp"])
        # Get the timestamps and scores for the current horse
        times = [r["timestamp"] for r in horse_rows]
        scores = [r["feeding_activity_score"] for r in horse_rows]

        # Plot the activity scores
        plot_scores = [
            float("nan") if score is None else score
            for score in scores
        ]
        ax.plot(
            times,
            plot_scores,
            marker="o",
            markersize=3,
            linewidth=1.2,
            color="tab:blue",
            label="Activity score"
        )

        # Show the low activity threshold
        if horse in baselines:
            threshold = baselines[horse] * aa.LOW_ACTIVITY_FACTOR

            ax.axhline(
                threshold,
                color="tab:orange",
                linestyle="--",
                linewidth=1,
                label=f"Threshold ({threshold:.2f})"
            )

        # Highlight the baseline period
        start = datetime.strptime(aa.BASELINE_START, aa.TIME_FORMAT)
        end = datetime.strptime(aa.BASELINE_END, aa.TIME_FORMAT)
        ax.axvspan(
            start, end,
            color="tab:green",
            alpha=0.15,
            label="Baseline period"
        )

        # Mark any low activity episodes found
        first_episode = True
        for ep in episodes:
            if ep["horse_id"] == horse:
                start = datetime.strptime(ep["start"], aa.TIME_FORMAT)
                end = datetime.strptime(ep["end"], aa.TIME_FORMAT)
                ax.axvspan(
                    start, end,
                    color="tab:red",
                    alpha=0.3,
                    label="Flagged episode" if first_episode else None
                )

                first_episode = False

        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Score")
        ax.set_title(horse, loc="left", fontsize=10)
        ax.legend(loc="lower right", fontsize=7, ncol=4)

    axes[-1].set_xlabel("Time")
    fig.autofmt_xdate()
    fig.suptitle("Feeding activity with flagged low-activity episodes")
    fig.tight_layout()
    fig.savefig(PLOT_FILE, dpi=130)
    print("Plot saved to:", PLOT_FILE)
    
if __name__ == "__main__":
    main()
