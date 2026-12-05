


from typing import Any

import numpy as np
import pandas as pd

import data_util as util
from data_model import L2FLinearRegression, NaiveBayes, PolynomialRegression, KNNRegression, ProfModel

import time

DATA_DIR = "prof_data/ratings_by_prof.json"


# List of models of the form (Model, hyperparameter, hyperparameter values to test)
MODELS: list[tuple[Any[ProfModel], dict[str, list[Any]]]] = [
    (NaiveBayes, {"var_smoothing": [1e-9, 2e-9, 3e-9]}),
    (PolynomialRegression, {"degree": [1, 2, 3]}),
    (KNNRegression, {"k": [1, 3, 5, 10, 15, 20, 25, 40, 65, 85, 125]}),
    (L2FLinearRegression, {"l2_coef": [0.0001, 0.001, 0.01, 0.1, 0.2, 0.5, 0.7, 1, 2, 3]}),
    (KNNRegression, {"k": [1, 3, 5, 10, 15, 20, 25, 40, 65, 85, 125], "cv_folds": [5, 10, 15]}),
]

def test_models():
    
    # Retrieve and scale the data
    X, y = util.read_from_json(DATA_DIR, samples=800)   # If we want to increase this without performance issues, we can use `x_cols=util.X_COLUMNS-{'department'}`
    X_train, X_test, y_train, y_test = util.split_data(X, y)
    
    X_train_scaled, X_test_scaled = util.map_features(X_train, X_test)
    
    # Satisfy python type checking
    assert isinstance(X_train_scaled, pd.DataFrame) and isinstance(X_test_scaled, pd.DataFrame), "Error mapping features."
    
    # Iterate through MODELS and its hyperparameters
    for Model, hps in MODELS:
        error, optimal_hp = Model().optimize(hps.copy(), X_train_scaled.to_numpy(), X_test_scaled.to_numpy(), y_train.to_numpy().ravel(), y_test.to_numpy())
        print(f"{Model.__name__}: {optimal_hp} is optimal with error = {error}.")
    

if __name__ == "__main__":
    start_time = time.time()
    test_models()
    print(f"Finished in {time.time() - start_time} seconds.")