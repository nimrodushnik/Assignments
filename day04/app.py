
# Import libraries
from flask import Flask, render_template, request  # Web application
import scipy.io as sio                            # Read MATLAB files
import numpy as np                                # Numerical calculations
import matplotlib
matplotlib.use("Agg")                             # Generate plots without opening a window
import matplotlib.pyplot as plt                   # Plotting
import re                                         # Find trial names using patterns
import io                                         # Store images in memory
import base64                                     # Convert images to text for HTML

# Create the Flask application
app = Flask(__name__)


# ---------------------------------
# DATA ANALYSIS
# ---------------------------------

# Function that receives a MATLAB file and returns a raster plot
def create_plot(file):

    # Load the MATLAB file and define sampling frequency
    data = sio.loadmat(file.stream, simplify_cells=True)
    fs = 1000

    # Find variables named Trial1, Trial2, etc., and sort numerically
    trial_names = sorted(
        [name for name in data if re.fullmatch(r"Trial\d+", name)],
        key=lambda name: int(name[5:])
    )

    # Create a new figure
    plt.figure()

    # Loop through all trials, starting the trial counter at 1
    for i, name in enumerate(trial_names, start=1):

        # Extract the lick signal and flatten it into a 1D array
        licks = np.ravel(data[name]["AnalogData"]["Button"]["Btn1"])

        # Detect transitions from 0 to 1 (lick onset)
        lick_idx = np.where(np.diff(np.r_[0, licks]) == 1)[0]

        # Convert sample indices to time in seconds
        lick_times = lick_idx / fs

        # Plot each lick as a black dot at its time and trial number
        plt.plot(lick_times, [i] * len(lick_times), "k.", markersize=4)

    # Add red dashed lines marking odor onset and offset
    plt.axvline(0, color="red", linestyle="--", label="Odor Start")
    plt.axvline(2, color="red", linestyle="--", label="Odor End")

    # Configure plot axes, labels, title, grid, and legend
    plt.xlim(-0.01, 7)
    plt.ylim(len(trial_names) + 1, 0)  # Invert Y-axis: trial 1 at top
    plt.yticks([1, 50, 100, 150, 200])
    plt.xlabel("Time (s)")
    plt.ylabel("Trial #")
    plt.title("Lick Raster Plot")
    plt.grid(True)
    plt.legend()

    # Create an empty in-memory binary file
    image = io.BytesIO()

    # Save the plot as a PNG image and close the figure
    plt.savefig(image, format="png", bbox_inches="tight")
    plt.close()

    # Return to the beginning of the image file
    image.seek(0)

    # Convert image to Base64 text so it can be displayed in HTML
    return base64.b64encode(image.getvalue()).decode("utf-8")


# ---------------------------------
# FLASK WEB APPLICATION
# ---------------------------------

# Connect the homepage ("/") to the home() function
# GET = opening the webpage; POST = uploading a file
@app.route("/", methods=["GET", "POST"])
def home():

    # Initially, no plot or error exists
    plot = None
    error = None

    # Check whether the user submitted a file
    if request.method == "POST":

        # Get the uploaded file from the HTML form
        file = request.files.get("file")

        # Check that a file was uploaded and has a .mat extension
        if file and file.filename.lower().endswith(".mat"):

            try:
                # Run the analysis and generate the plot
                plot = create_plot(file)

            except Exception as e:
                # Display the error if analysis fails
                error = str(e)
                print("ERROR:", e)

        else:
            error = "Please upload a .mat file."

    # Load the HTML page and send it the plot and error variables
    return render_template("index.html", plot=plot, error=error)


# ---------------------------------
# RUN APPLICATION
# ---------------------------------

# Start Flask only when this file is executed directly
if __name__ == "__main__":
    app.run(debug=True)
