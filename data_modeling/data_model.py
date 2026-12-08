


from typing import Any
from operator import itemgetter

import numpy as np
from sklearn.model_selection import KFold, cross_val_score
from sklearn.neighbors import KNeighborsRegressor

import data_util as util

import numpy as np
from sklearn.metrics import mean_squared_error, root_mean_squared_error, mean_absolute_error

from sklearn.naive_bayes import GaussianNB

from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge, RidgeCV
from sklearn.svm import SVR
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

    def get_rmse(self, X_test: np.ndarray, y_test: np.ndarray) -> float:
        return root_mean_squared_error(y_test, self.predict(X_test))

    def get_mae(self, X_test: np.ndarray, y_test: np.ndarray) -> float:
        return mean_absolute_error(y_test, self.predict(X_test))
    
    def optimize(self, hp: dict[str, list], X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray) -> tuple[float, Any]:
        """
        Run through all hyperparameters in hp and their possible values.
        Return a tuple of the error and optimal hyperparameters
        
        Example:
        >>> KNNRegression().optimize({"k": [1, 2, 5], "cv_folds": [5, 10, 15]}, ...)
        [error, {"k": optimal_k, "cv_folds": optimal_cv_folds}]
        """
        
        # Pull out keys in hp that do not have a list value. These are the hps that we do not have to iterate through.
        fixed_hps = {hp_name: hp.pop(hp_name) for hp_name in hp.copy() if not isinstance(hp[hp_name], list)}
        
        # If no hps are left to iterate, we are done.
        if not hp:
            trained_model = self.__class__(**fixed_hps).train(X_train, y_train)
            mse_error = trained_model.get_error(X_test, y_test)
            rmse_error = trained_model.get_rmse(X_test, y_test)
            mae_error = trained_model.get_mae(X_test, y_test)
            return mse_error, rmse_error, mae_error, fixed_hps
        
        # Iterate through the next hp in `hp` and get the smallest error using recursion.
        
        next_hp = list(hp)[0]
        mse_errors = []
        # rmse_errors = []
        # mae_errors = []
        for value in hp.pop(next_hp):
            fixed_hps[next_hp] = value
            mse_errors.append(self.optimize({**hp, **fixed_hps}, X_train, X_test, y_train, y_test))
        
        # Return the best value based on the error
        return min(mse_errors, key=itemgetter(0))
    
    def optimize_hp(self, hp_name: str, values: list, X_train: np.ndarray, X_test: np.ndarray, y_train: np.ndarray, y_test: np.ndarray, /, graph: bool = False) -> tuple[Any, float]:
        """
        Optimize 1 hyperparameter.
        Use `ProfModel.optimize` to optimize on multiple hyperparameters.
        
        Use `graph=True` to visualize the hyperparameter to the error in a line graph.
        """
               
        # Collect all the errors for each given value of the hp.
        errors = []
        for value in values:
            model = self.__class__(**{hp_name: value})
            model = model.train(X_train, y_train)
            train_error = model.get_error(X_train, y_train)
            test_error = model.get_error(X_test, y_test)
            errors.append([train_error, test_error])
            
        if graph:
            util.graph_data(values, errors, xlabel=hp_name, title=f"{self.__class__.__name__} Hyperparameters", labels=["train error", "test error"])
            
        # Return the best value based on the error. Matching errors will return the smaller hyperparameter
        return min(errors)


class NaiveBayes(ProfModel):
    """
    Categorical Naive Bayes
    ---
    Source credit goes to https://scikit-learn.org/stable/modules/naive_bayes.html.
    """
        
    nb: GaussianNB
    
    def __init__(self, var_smoothing=1e-9):
        self.nb = GaussianNB(var_smoothing=var_smoothing)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> NaiveBayes:
        self.nb.fit(X_train, util.convert_y_to_discrete(y_train))
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.nb.predict(X_test)

class PolynomialRegression(ProfModel):
    """
    Polynomial Regression
    ---
    Source credit goes to https://scikit-learn.org/stable/modules/linear_model.html.
    """
    
    model: Pipeline
    
    def __init__(self, degree: int = 1):
        # Use a pipeline to convert PolynomialFeatures' matrix coefficients into a column vector of predicted values.
        self.model = Pipeline([
            ('poly', PolynomialFeatures(degree=degree)),
            ('linear', LinearRegression())
        ])
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> PolynomialRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)  # type: ignore (predict will never return a tuple)


class KNNRegression(ProfModel):
    
    """
    For KNNRegression, treat X_train, y_train as the train split and X_test, y_test as the validation split.
    """
    
    model: KNeighborsRegressor
    cv_folds: int | KFold | None = KFold(n_splits=5, shuffle=True, random_state=42)
    
    def __init__(self, k: int = 5, n_splits: int | None = None, cv_folds: int | None = None):
        self.model = KNeighborsRegressor(k)
        
        assert not (cv_folds and n_splits), "KNNRegression only accepts one of cv_folds or n_splits, not both."
        if cv_folds:
            self.cv_folds = cv_folds
        if n_splits:
            self.cv_folds = KFold(n_splits=5, shuffle=True, random_state=42)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> KNNRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)
    
    # # Cross validation also works but mse allows us to compare the error with other tests
    # def get_error(self, X_test: np.ndarray, y_test: np.ndarray) -> float:
    #     return -cross_val_score(self.model, X_test, y_test, cv=self.cv_folds, scoring='neg_root_mean_squared_error').mean()



# This class does not have a hyperparameter to optimize or regularization, instead use Ridge
class OLSLinearRegression(ProfModel):
    
    model: LinearRegression
    
    def __init__(self):
        self.model = LinearRegression()
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> OLSLinearRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)


# Ridge is LinarRegression with L2 Regularization
class L2FLinearRegression(ProfModel):
    
    model: Ridge
    
    def __init__(self, l2_coef: float = 1):
        self.model = Ridge(l2_coef)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> L2FLinearRegression:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)
    
class SVMRegression(ProfModel):
    
    model: SVR
    
    def __init__(self, C: int = 1):
        self.model = SVR(kernel="linear", C=C)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> SVR:
        self.model.fit(X_train, y_train)
        return self
    
    def predict(self, X_test: np.ndarray) -> np.ndarray:
        return self.model.predict(X_test)
