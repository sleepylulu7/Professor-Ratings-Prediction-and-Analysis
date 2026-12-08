


from typing import Any

import numpy as np
import pandas as pd

import data_util as util
from data_model import L2FLinearRegression, PolynomialRegression, KNNRegression, SVMRegression, ProfModel
from sklearn.metrics import mean_squared_error, root_mean_squared_error, mean_absolute_error

import time

DATA_DIR = "../prof_data/ratings_by_prof.json"
SAMPLES = 800

# List of models of the form (Model, hyperparameter, hyperparameter values to test)
MODELS: list[tuple[Any[ProfModel], dict[str, list[Any]]]] = [
    # (PolynomialRegression, {"degree": [1, 2, 3]}),
    # (KNNRegression, {"k": [1, 3, 5, 10, 15, 20, 25, 40, 65, 85, 125]}),
    (L2FLinearRegression, {"l2_coef": [0.1, 0.2, 0.5, 0.7, 1, 2, 5, 7, 10, 20, 50, 70, 100, 200, 500]}),
    # (SVMRegression, {"C": [0.00501187, 0.00647308, 0.00836031, 0.01079775, 0.01394583,
    #    0.01801174, 0.02326305, 0.03004539, 0.03880511, 0.05011872]}) #source: np.logspace(-2.3, -1.3, 10) from https://scikit-learn.org/stable/auto_examples/svm/plot_svm_scale_c.html#sphx-glr-auto-examples-svm-plot-svm-scale-c-py
]

def test_models():
    
    # Retrieve and scale the data
    X, y = util.read_from_json(DATA_DIR, samples=SAMPLES)   # If we want to increase this without performance issues, we can use `x_cols=util.X_COLUMNS-{'department'}`
    X_train, X_test, y_train, y_test = util.split_data(X, y)
    
    X_train_scaled, X_test_scaled = util.map_features(X_train, X_test)
    
    # Satisfy python type checking
    assert isinstance(X_train_scaled, pd.DataFrame) and isinstance(X_test_scaled, pd.DataFrame), "Error mapping features."
    
    # Iterate through MODELS and its hyperparameters
    for Model, hps in MODELS:
        mse, rmse, mae, optimal_hp = Model().optimize(hps.copy(), X_train_scaled.to_numpy(), X_test_scaled.to_numpy(), y_train.to_numpy().ravel(), y_test.to_numpy())
        print(f"{Model.__name__}: {optimal_hp} is optimal.")
        # mse = Model().get_error(X_test, y_test)
        # rmse = Model().get_rmse(X_test, y_test)
        # mae = Model().get_mae(X_test, y_test)
        print(f"MSE = {mse}, RMSE = {rmse}, MAE = {mae}")

def get_train_test():
    #Fetch and return X_train_scaled, X_test_scaled, y_train, and y_test data from the directory.

    X, y = util.read_from_json(DATA_DIR, samples=SAMPLES)   # If we want to increase this without performance issues, we can use `x_cols=util.X_COLUMNS-{'department'}`
    X_train, X_test, y_train, y_test = util.split_data(X, y)
        
    X_train_scaled, X_test_scaled = util.map_features(X_train, X_test)
        
    # Satisfy python type checking
    assert isinstance(X_train_scaled, pd.DataFrame) and isinstance(X_test_scaled, pd.DataFrame), "Error mapping features."

    return X_train_scaled, X_test_scaled, y_train, y_test

def visualise_model_performance():
    X_train_scaled, X_test_scaled, y_train, y_test = get_train_test()

    for Model, hps in MODELS:
        # extract hp name and values
        hp_name = list(hps.keys())[0]
        # print(hp_name)
        hp_values = hps[hp_name]

        #for each model, generate performance-vs-hyperparameter graph
        Model().optimize_hp(hp_name, hp_values, X_train_scaled.to_numpy(), X_test_scaled.to_numpy(), y_train.to_numpy().ravel(), y_test.to_numpy(), 
                          graph=True)

if __name__ == "__main__":
    start_time = time.time()
    # test_models()
    visualise_model_performance()
    print(f"Finished in {time.time() - start_time} seconds.")