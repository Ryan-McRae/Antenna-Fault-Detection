"""The models used to predict the fault type."""

from sklearn import tree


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
