
from flask import Flask, render_template, request
import scipy.io as sio
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import re
import io
import base64

app = Flask(__name__)

# Experiment settings
fs = 1000
odor_start = 0
odor_end = 2
time_end = 7
bin_size = 0.25


# ---------------------------------
# EXTRACT LICK DATA
# ---------------------------------

def extract_licks(file):

    # Load the uploaded MATLAB file
    data = sio.loadmat(file.stream, simplify_cells=True)

    # Find and sort trials
    trial_names = sorted(
        [name for name in data if re.fullmatch(r"Trial\d+", name)],
        key=lambda name: int(name[5:])
    )

    if not trial_names:
        raise ValueError("No trials found in the file.")

    all_licks = []

    # Extract lick times from each trial
    for name in trial_names:
        licks = np.ravel(data[name]["AnalogData"]["Button"]["Btn1"])

        lick_idx = np.where(np.diff(np.r_[0, licks]) == 1)[0]
        lick_times = lick_idx / fs

        all_licks.append(lick_times)

    return all_licks


# ---------------------------------
# CONVERT FIGURE TO IMAGE
# ---------------------------------

def save_image():

    # Save the current figure in memory
    image = io.BytesIO()
    plt.savefig(image, format="png", dpi=150, bbox_inches="tight")
    plt.close()

    # Convert image to text for HTML
    return base64.b64encode(image.getvalue()).decode("utf-8")


# ---------------------------------
# FIGURE 1: RASTER PLOT
# ---------------------------------

def raster_plot(all_licks):

    plt.figure()

    for i, lick_times in enumerate(all_licks, start=1):
        plt.plot(lick_times, [i] * len(lick_times),
                 "k.", markersize=4)

    plt.axvline(odor_start, color="red", linestyle="--",
                label="Odor Start")

    plt.axvline(odor_end, color="red", linestyle="--",
                label="Odor End")

    plt.xlim(-0.01, time_end)

    # Display trial numbers without extending the axis
    ticks = [1, 50, 100, 150, 200]
    plt.yticks([t for t in ticks if t <= len(all_licks)])
    plt.ylim(len(all_licks) + 1, 0)

    plt.xlabel("Time (s)")
    plt.ylabel("Trial #")
    plt.title("Lick Raster Plot")
    plt.grid(True)
    plt.legend()

    return save_image()


# ---------------------------------
# FIGURE 2: LICK RATE
# ---------------------------------

def lick_rate_plot(all_licks):

    # Combine lick times from all trials
    combined_licks = np.concatenate(all_licks)

    # Divide time into 250 ms bins
    bins = np.arange(0, time_end + bin_size, bin_size)

    # Count the number of licks in each bin
    counts, edges = np.histogram(combined_licks, bins=bins)

    # Calculate average licks per second per trial
    lick_rate = counts / (len(all_licks) * bin_size)

    plt.figure()

    plt.bar(edges[:-1], lick_rate,
            width=bin_size, align="edge",
            color="#3568b7", edgecolor="white")

    plt.axvline(odor_start, color="red", linestyle="--",
                label="Odor Start")

    plt.axvline(odor_end, color="red", linestyle="--",
                label="Odor End")

    plt.xlim(-0.01, time_end)
    plt.xlabel("Time (s)")
    plt.ylabel("Licks/s/trial")
    plt.title("Average Lick Rate")
    plt.grid(True, alpha=0.3)
    plt.legend()

    return save_image()


# ---------------------------------
# FIGURE 3: LICKS PER TRIAL
# ---------------------------------

def per_trial_plot(all_licks):

    # Count all detected licks in each trial
    lick_counts = [len(licks) for licks in all_licks]

    # Generate trial numbers
    trials = np.arange(1, len(all_licks) + 1)

    plt.figure()

    plt.plot(trials, lick_counts,
             color="#3568b7", marker="o",
             markersize=3, linewidth=1)

    plt.xlabel("Trial #")
    plt.ylabel("Number of licks")
    plt.title("Licks per Trial")
    plt.ylim(bottom=0)
    plt.grid(True, alpha=0.3)

    return save_image()


# ---------------------------------
# ORIGINAL FUNCTION FOR TESTING
# ---------------------------------

def create_plot(file):

    # Keep the original function compatible with test_app.py
    return raster_plot(extract_licks(file))


# ---------------------------------
# FLASK WEB APPLICATION
# ---------------------------------

@app.route("/", methods=["GET", "POST"])
def home():

    plot = None
    rate_plot = None
    trial_plot = None
    explanations = {}
    error = None

    if request.method == "POST":

        file = request.files.get("file")

        if file and file.filename.lower().endswith(".mat"):

            try:
                # Extract data once
                all_licks = extract_licks(file)

                # Generate all three figures
                plot = raster_plot(all_licks)
                rate_plot = lick_rate_plot(all_licks)
                trial_plot = per_trial_plot(all_licks)

                # Calculate information for the explanations
                n_trials = len(all_licks)
                total_licks = sum(len(licks) for licks in all_licks)
                mean_licks = total_licks / n_trials

                displayed_licks = sum(
                    np.count_nonzero(
                        (licks >= 0) & (licks <= time_end)
                    )
                    for licks in all_licks
                )

                # Generate an explanation for each figure
                explanations = {

                    "raster": (
                        f"This raster plot displays {n_trials} trials "
                        f"with {displayed_licks} licking events in the "
                        f"displayed time window. Each row represents "
                        f"one trial, and each black dot represents "
                        f"a detected lick. The red dashed lines "
                        f"indicate odor onset at {odor_start} seconds "
                        f"and offset at {odor_end} seconds. "
                        f"The odor duration is "
                        f"{odor_end - odor_start} seconds. "
                        f"The displayed time window is "
                        f"0-{time_end} seconds."
                    ),

                    "rate": (
                        f"This histogram shows the average licking "
                        f"rate across {n_trials} trials. Each bar "
                        f"represents a {bin_size * 1000:.0f} ms "
                        f"time window. The Y-axis represents the "
                        f"average number of licks per second per trial. "
                        f"The red dashed lines indicate odor "
                        f"onset and offset."
                    ),

                    "trial": (
                        f"This figure shows the total number of "
                        f"detected licks in each of the {n_trials} "
                        f"trials. The session contains {total_licks} "
                        f"licks, with an average of "
                        f"{mean_licks:.2f} licks per trial. "
                        f"The figure allows you to examine changes "
                        f"in licking behavior throughout the session."
                    )
                }

            except Exception as e:
                error = str(e)
                print("ERROR:", e)

                plot = None
                rate_plot = None
                trial_plot = None

        else:
            error = "Please upload a .mat file."

    # Send all figures and explanations to HTML
    return render_template(
        "index.html",
        plot=plot,
        rate_plot=rate_plot,
        trial_plot=trial_plot,
        explanations=explanations,
        error=error
    )


# Start Flask
if __name__ == "__main__":
    app.run(debug=True)
