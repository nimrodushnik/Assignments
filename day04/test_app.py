
# Import libraries for testing and data generation
import unittest                  # Python testing framework
import io                        # In-memory files
import base64                    # Decode image data
import numpy as np               # Create artificial data
import scipy.io as sio           # Create MATLAB files

from werkzeug.datastructures import FileStorage  # Simulate uploaded files
from app import app, create_plot                 # Import our Flask app and analysis


# ---------------------------------
# TEST CLASS
# ---------------------------------

# Group all tests into one class
class TestApp(unittest.TestCase):

    # Runs automatically before each test
    def setUp(self):
        self.client = app.test_client()  # Simulate a browser


    # TEST 1: Check that the homepage loads successfully
    def test_homepage(self):

        # Simulate opening the webpage
        response = self.client.get("/")

        # Check that the server responds with status 200 (success)
        self.assertEqual(response.status_code, 200)


    # TEST 2: Check that invalid file types are rejected
    def test_invalid_file(self):

        # Simulate uploading a text file
        response = self.client.post(
            "/",
            data={"file": (io.BytesIO(b"hello"), "test.txt")}
        )

        # Check that the expected error message appears
        self.assertIn(b"Please upload a .mat file", response.data)


    # TEST 3: Check that a MATLAB file generates a plot
    def test_mat_file(self):

        # Create an empty file in memory
        mat_file = io.BytesIO()

        # Create artificial MATLAB data containing one trial
        data = {
            "Trial1": {
                "AnalogData": {
                    "Button": {
                        "Btn1": np.array([0, 1, 1, 0, 1, 0])
                    }
                }
            }
        }

        # Save the data as a MATLAB file
        sio.savemat(mat_file, data)
        mat_file.seek(0)

        # Simulate uploading the MATLAB file
        response = self.client.post(
            "/",
            data={"file": (mat_file, "test.mat")}
        )

        # Check that the webpage loaded successfully
        self.assertEqual(response.status_code, 200)

        # Check that the webpage contains an embedded PNG image
        self.assertIn(b"data:image/png;base64,", response.data)


    # TEST 4: Check that the generated image is a PNG
    def test_plot_image(self):

        # Create an empty file in memory
        mat_file = io.BytesIO()

        # Create artificial lick data
        data = {
            "Trial1": {
                "AnalogData": {
                    "Button": {
                        "Btn1": np.array([0, 1, 1, 0, 1, 0])
                    }
                }
            }
        }

        # Save the data as a MATLAB file
        sio.savemat(mat_file, data)
        mat_file.seek(0)

        # Wrap the file as a Flask-compatible uploaded file
        file = FileStorage(stream=mat_file, filename="test.mat")

        # Run the analysis function directly
        result = create_plot(file)

        # Convert the Base64 result back into image bytes
        image_bytes = base64.b64decode(result)

        # Check that the image starts with the PNG file signature
        self.assertTrue(image_bytes.startswith(b"\x89PNG"))


# ---------------------------------
# RUN TESTS
# ---------------------------------

# Run tests only when executing test_app.py directly
if __name__ == "__main__":

    # Collect all test methods from TestApp
    suite = unittest.TestLoader().loadTestsFromTestCase(TestApp)

    # Customize how test results are printed
    class SimpleTestResult(unittest.TextTestResult):

        # Print OK when a test passes
        def addSuccess(self, test):
            super().addSuccess(test)
            print(f"{test._testMethodName} - OK")

        # Print FAILED when a test assertion fails
        def addFailure(self, test, err):
            super().addFailure(test, err)
            print(f"{test._testMethodName} - FAILED")

        # Print FAILED when a test raises an unexpected error
        def addError(self, test, err):
            super().addError(test, err)
            print(f"{test._testMethodName} - FAILED")

    # Create a test runner with our custom output format
    runner = unittest.TextTestRunner(
        stream=__import__("sys").stdout,
        verbosity=0,
        resultclass=SimpleTestResult
    )

    # Execute all tests
    runner.run(suite)
