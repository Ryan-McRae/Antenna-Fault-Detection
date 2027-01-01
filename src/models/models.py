"""The models used to predict the fault type."""

import matplotlib.pyplot as plt
from sklearn import tree


def train_tree(x_train, y_train):
    """Train a decision tree.

    The random state is fixed so that we get the same tree every time.

    Args:
        x_train: The features to train on.
        y_train: The fault type for each row in x_train.

    Returns:
        The trained decision tree.
    """
    clf_model = tree.DecisionTreeClassifier(random_state=42)
    return clf_model.fit(x_train, y_train)


def decision_tree(x_train, y_train, x_predict):
    """Train a decision tree and use it to make predictions.

    Args:
        x_train: The features to train on.
        y_train: The fault type for each row in x_train.
        x_predict: The features we want to predict the fault type for.

    Returns:
        The predicted fault type for each row in x_predict.
    """
    clf_model = tree.DecisionTreeClassifier()
    clf_model = clf_model.fit(x_train, y_train)
    y_predict = clf_model.predict(x_predict)

    return y_predict
