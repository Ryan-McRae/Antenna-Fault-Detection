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
    return train_tree(x_train, y_train).predict(x_predict)


def save_tree_plot(x_train, y_train, feature_names, class_names, path):
    """Train a decision tree and save a picture of its splits.

    Args:
        x_train: The features to train on.
        y_train: The fault type for each row in x_train.
        feature_names: The name of each feature, in the same order as x_train.
        class_names: The name of each fault type, in order from 0 to 5.
        path: Where to save the picture.
    """
    fig, ax = plt.subplots(figsize=(15, 10))
    tree.plot_tree(
        train_tree(x_train, y_train),
        feature_names=feature_names,
        class_names=class_names,
        filled=True,
        rounded=True,
        impurity=False,
        fontsize=10,
        ax=ax,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
