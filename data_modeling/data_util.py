"""
This file handles feature mapping, splitting, and data visualization for models under `data_modeling/`.
"""


from matplotlib import pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import OneHotEncoder

SEED = 42

vectorizer = CountVectorizer(binary=True, stop_words='english')
encoder = OneHotEncoder(handle_unknown='ignore')

def split_data(X: pd.DataFrame, y: pd.DataFrame, test_ratio: float = 0.2) -> list[pd.DataFrame]:
    return train_test_split(X, y, test_size=test_ratio, random_state=SEED)

def graph_data(x: np.ndarray | list, *y: np.ndarray | list, xlabel: str = "Hyperparameter", ylabel: str = "Error", labels: list[str] = [], title: str = "Hyperparameter Vs Error"):
    # print("x:")
    # print(x)

    print("y:")
    print(y)
    print("y[0]:")
    print(y[0])
    # print("y[1]:")
    # print(y[1])
    print("labels:")
    print(labels)

    y = y[0]

    #where y is a c x p matrix, I think? c the number of different hps, p the number of pts per hp
    # for i in range(len(y)):
    #     print(i)
    #     plt.plot(x, y[i], color=['b', 'g', 'r', 'y', 'p'][i % 5], label=labels[i] if i < len(labels) else f"Hyperparameter {i}")
    plt.plot(x, y,  label=labels)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)
    # if len(y) > 1:
    #     plt.legend()
    plt.legend()
    plt.show()

def scale_min_max(X_train: np.ndarray, X_test: np.ndarray | None = None):
    scale = lambda data: (data - X_train.min()) / (X_train.max() - X_train.min())
    return scale(X_train) if X_test is None else (scale(X_train), scale(X_test))

def scale_standard(X_train: np.ndarray, X_test: np.ndarray | None = None):
    scale = lambda data: (data - X_train.mean()) / X_train.std()
    return scale(X_train) if X_test is None else (scale(X_train), scale(X_test))

"""
json_data:
    avg_grade:              float           (# from 0 to 100)
    avg_rating:             float           (# from 1 to 5)
    avg_wta:                float           (# from 0 to 100)
    difficulty:             float           (# from 0 to 100)
    college:                str     
    department:             str     
    gender:                 str -> int      (0: female, 1: no gender, 2: male)
    reviews:                int             (# of reviews on the prof)
    year:                   int             (level of course)
    accessible:             binary
    attendance_required:    binary
    gives_feedback:         binary
    group_projects:         binary
    homework_heavy:         binary
    lecture_heavy:          binary
    online:                 binary
    pop_quizzes:            binary
    test_heavy:             binary
    textbook_required:      binary
"""

X_COLUMNS = {
    'avg_grade',
    'difficulty',
    'college',
    'department',
    'gender',
    'year',
    'accessible',
    'attendance_required',
    'gives_feedback',
    'group_projects',
    'homework_heavy',
    'lecture_heavy',
    'online',
    'pop_quizzes',
    'test_heavy',
    'textbook_required'
}
Y_COLUMNS = {
    'avg_rating'
}

def read_from_json(path: str, y_cols: list[str] | set[str] = Y_COLUMNS, x_cols: list[str] | set[str] = X_COLUMNS, samples: int = 500) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_json(path, orient="index").sample(n=samples, random_state=SEED)
    
    df['gender'] = df['gender'].map({"F": 0, "unknown": 1, "M": 2})
    df['year'] = df['year'].replace("unknown", 1)
    df['avg_grade'] = df['avg_grade'].replace("unknown", 83.46088)  # default to near average grade (83.46088)
    df['avg_wta'] = df['avg_wta'].replace("unknown", 68.7384)  # default to near average would take again percentage (68.7384)
    
    return df[list(x_cols)], df[list(y_cols)]


"""
scaled_data:
    avg_grade:      (standard scaling)
    avg_rating:     (standard scaling)
    avg_wta:        (standard scaling)
    difficulty:     (standard scaling)
"""

def map_features(train: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame | tuple[pd.DataFrame, pd.DataFrame]:
    std_scale_features = ['avg_grade', 'avg_rating', 'avg_wta', 'difficulty']
    str_vectorize_features = ['department']
    str_encode_features = ['college']
    
    train = train.copy()
    test = test.copy()
    
    # Standard scale the marks and floats to work more closely with the binary features
    for feature in std_scale_features:
        if feature not in list(train):
            continue
        train[feature], test[feature] = scale_standard(train[feature].to_numpy(), test[feature].to_numpy())
    
    # Vectorize the department string
    for feature in str_vectorize_features:
        if feature not in list(train):
            continue
        
        train_vec = vectorizer.fit_transform(train[feature].to_numpy())
        test_vec = vectorizer.transform(test[feature].to_numpy())
        
        vec_cols = [f"{feature}_{word}" for word in vectorizer.get_feature_names_out()]
    
        train = pd.concat([train.drop(feature, axis=1), pd.DataFrame(train_vec.toarray(), columns=vec_cols, index=train.index)], axis=1)
        test = pd.concat([test.drop(feature, axis=1), pd.DataFrame(test_vec.toarray(), columns=vec_cols, index=test.index)], axis=1)
    
    # Encode the college string using One Hot
    for feature in str_encode_features:
        if feature not in list(train):
            continue
        
        train_vec = encoder.fit_transform(train[[feature]])
        test_vec = encoder.transform(test[[feature]])
        
        vec_cols = [feature_name.replace(' ', '') for feature_name in encoder.get_feature_names_out()]
        
        train = pd.concat([train.drop(feature, axis=1), pd.DataFrame(train_vec.toarray(), columns=vec_cols, index=train.index)], axis=1)
        test = pd.concat([test.drop(feature, axis=1), pd.DataFrame(test_vec.toarray(), columns=vec_cols, index=test.index)], axis=1)
    
    return train, test

def convert_y_to_discrete(y_train: np.ndarray, y_test: np.ndarray | None = None):
    return np.round(y_train) if y_test is None else (np.round(y_train), np.round(y_test))

