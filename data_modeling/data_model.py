


from typing import Any

import numpy as np
from sklearn.model_selection import KFold, cross_val_score
from sklearn.neighbors import KNeighborsRegressor

import data_util as util

import numpy as np
from sklearn.metrics import mean_squared_error

from sklearn.naive_bayes import GaussianNB

from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline


class ProfModel():
    
    def __init__(self):
        pass
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> ProfModel:
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return X_test
    
    def get_error(self, X_test: np.ndarray, y_test: np.ndarray) -> float:
        return mean_squared_error(y_test, self.predict(X_test))
    
    # Test all values in `values` under the parameter `hp_name` in the class __init__
    # Return a tuple of the error and optimal hyperparameter
    # Example:
    # >>> PolynomialRegression().optimize({"degree": [1, 2, 3], ...}, ...) -> [error, {hyperparameter_values}]
    def optimize(self, hp: dict, X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray) -> tuple[Any, float] | float:
        # Pull out keys in hp that do not have a list value. These are the hps that we do not have to iterate through.
        fixed_hps = {hp_name: hp.pop(hp_name) for hp_name in hp.copy() if not isinstance(hp[hp_name], list)}
        
        # If no hps are left to iterate, we are done.
        if not hp:
            return self.__class__(**fixed_hps).train(X_train, y_train).get_error(X_test, y_test)
        
        # Iterate through the next hp in `hp` and get the smallest error using recursion.
        next_hp = list(hp)[0]
        errors = []
        for value in hp.pop(next_hp):
            fixed_hps[next_hp] = value
            errors.append([self.optimize({**hp, **fixed_hps}, X_train, X_test, y_train, y_test), str(fixed_hps)])
        return min(errors)
    
    def optimize_one_hp(self, hp_name: str, values: list, X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray) -> tuple[Any, float]:
        errors = []
        for value in values:
            model = self.__class__(**{hp_name: value})
            errors.append([model.train(X_train, y_train).get_error(X_test, y_test), value])
        return min(errors)
    
    def graph_hp_to_error(self, hp_name: str, values: list, X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray) -> None:
        errors = []
        for value in values:
            model = self.__class__(**{hp_name: value})
            errors.append(model.train(X_train, y_train).get_error(X_test, y_test))
        util.graph_data(values, errors, xlabel=hp_name, title=f"{self.__class__.__name__} Hyperparameters")


"""
Categorical Naive Bayes
---
Credit goes to https://scikit-learn.org/stable/modules/naive_bayes.html.
"""
class NaiveBayes(ProfModel):
    
    nb: GaussianNB
    
    def __init__(self, var_smoothing=1e-9):
        self.nb = GaussianNB(var_smoothing=var_smoothing)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> NaiveBayes:
        self.nb.fit(X_train, util.convert_y_to_discrete(y_train))
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.nb.predict(X_test)


"""
Polynomial Regression
---
Credit goes to https://scikit-learn.org/stable/modules/linear_model.html.
"""
class PolynomialRegression(ProfModel):
    
    model: Pipeline
    
    def __init__(self, degree: int = 1):
        self.model = Pipeline([
            ('poly', PolynomialFeatures(degree=degree)),
            ('linear', LinearRegression())
        ])
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> PolynomialRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)  # type: ignore


class KNNRegression(ProfModel):
    
    model: KNeighborsRegressor
    cv_folds: int | KFold | None = KFold(n_splits=5, shuffle=True, random_state=42)
    
    def __init__(self, k: int = 5):
        self.model = KNeighborsRegressor(k)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> KNNRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)
    
    # # Cross validation also works but mse allows us to compare the error with other tests
    # def get_error(self, X_test: np.ndarray, y_test: np.ndarray) -> float:
    #     return -cross_val_score(self.model, X_test, y_test, cv=self.cv_folds, scoring='neg_root_mean_squared_error').mean()



class ProfLinearRegression(ProfModel):
    
    model: LinearRegression
    
    def __init__(self, n_jobs: int = 1):
        self.model = LinearRegression(n_jobs=n_jobs)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> ProfLinearRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)



