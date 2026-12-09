# Professor Ratings Prediction & Analysis
Codebase for gathering, preprocessing, and modelling RateMyProfessor data to predict professor ratings from course design choices such as required attendance, textbooks, and difficulty.

Setup
1. Run `python -m pip install -r requirements.txt` in your python environment if you are missing any required dependencies.

Build and Run
1. Run data_visualization/visualization.py for data visualization
2. Run data_modeling/model_main.py for model training, testing and performance metrics

NOTE: the DATA_DIR constant at the top of model_main.py may cause a "directory not found" error.
If this is the case, switch its value to the commented-out line:

    DATA_DIR = "../prof_data/ratings_by_prof.json"
    # data directory
    # depending on machine, if there is a directory-not-found error, use
    # DATA_DIR = "/prof_data/ratings_by_prof.json"