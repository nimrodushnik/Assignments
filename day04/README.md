day04: 
Took my day03 assignment and turned it into a a web page where you can upload your mice data to generate a lick raster plot.
prompt:
"Convert my existing Python data analysis script into a simple Flask web application. 
The web page should allow users to upload a .mat file and display the raster plot in the browser.
Add a clean design including a title, a short explanation of the analysis and a button to generate the plot."

day05:
added tests to the webpage code.
Homepage test: Checks that the Flask webpage loads successfully. 
Invalid file test: Checks that uploading a file that isn't .mat produces an error message. 
MATLAB file test: Creates artificial MATLAB data, uploads it, and checks that a raster plot is generated. 
PNG image test: Checks that the generated plot is actually a PNG image.
prompt:
"Add automated tests to my existing Flask web application. Keep the tests in a separate file, without changing the original app.py.
Print each test's name followed by OK or FAILED. Keep the code simple, and briefly explain what each test does and how to run it in VS Code."
