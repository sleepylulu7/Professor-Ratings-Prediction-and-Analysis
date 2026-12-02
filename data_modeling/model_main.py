


from typing import Any

import numpy as np
import pandas as pd

import data_util as util
from data_model import NaiveBayes, PolynomialRegression, KNNRegression, ProfLinearRegression, ProfModel

DATA_DIR = "prof_data/ratings_by_prof.json"


# List of models of the form (Model, hyperparameter, hyperparameter values to test)
MODELS: list[tuple[Any[ProfModel], dict[str, list[Any]]]] = [
    (NaiveBayes, {"var_smoothing": [1e-9, 2e-9, 3e-9]}),
    (PolynomialRegression, {"degree": [1, 2, 3]}),
    (KNNRegression, {"k": [1, 3, 5, 10, 15, 20, 25, 40, 65, 85, 125]}),
    (ProfLinearRegression, {"n_jobs": [1, 2, 3]}),
]

def test_models():
    
    # Retrieve and scale the data
    X, y = util.read_from_json(DATA_DIR)
    X_train, X_test, y_train, y_test = util.split_data(X, y)
    
    X_train_scaled, X_test_scaled = util.map_features(X_train, X_test)
    
    # Satisfy python type checking
    assert isinstance(X_train_scaled, pd.DataFrame) and isinstance(X_test_scaled, pd.DataFrame), "Error mapping features."
    
    # Iterate through MODELS and its hyperparameters
    for Model, hps in MODELS:
        error, optimal_hp = Model().optimize(hps.copy(), X_train_scaled.to_numpy(), X_test_scaled.to_numpy(), y_train.to_numpy().ravel(), y_test.to_numpy())
        print(f"{Model.__name__}: {optimal_hp} is optimal with error = {error}.")
        Model().graph_hp_to_error(*(list(hps.items())[0]), X_train_scaled.to_numpy(), X_test_scaled.to_numpy(), y_train.to_numpy().ravel(), y_test.to_numpy())
    

if __name__ == "__main__":
    test_models()