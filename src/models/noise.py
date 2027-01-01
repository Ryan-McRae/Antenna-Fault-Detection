"""Tests how well each model handles noisy measurements.

The dataset is very clean, so the scores on it don't tell us much. Adding noise
gives us a better idea of which model would hold up on real measurements.
"""

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier


def get_models():
    """Get the models we want to compare.

    The baseline always predicts the same fault type. It is there to show what a
    model that has learned nothing would score.

    Returns:
        A dictionary with the name of each model and the untrained model.
    """
    return {
        "Baseline": DummyClassifier(),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "KNN": KNeighborsClassifier(),
    }


def noise_test(x_train, y_train, x_val, y_val, levels, repeats=20):
    """Score each model as more and more noise is added.

    The models are trained on the clean training set. The noise is only added to
    the validation set. It is random, so each level is repeated a few times and
    averaged, otherwise one lucky run could change the result.

    Args:
        x_train: The features to train on.
        y_train: The fault type for each row in x_train.
        x_val: The features to add noise to and score on.
        y_val: The fault type for each row in x_val.
        levels: The noise levels to test, in standard deviations.
        repeats: How many times to repeat each noise level.

    Returns:
        A dictionary with the name of each model and a list of its average
        accuracy at each noise level.
    """
    rng = np.random.default_rng(42)
    results = {}

    for name, model in get_models().items():
        model.fit(x_train, y_train)
        results[name] = []

        for level in levels:
            scores = []
            for _ in range(repeats):
                noise = rng.normal(0, level, x_val.shape)
                scores.append(model.score(x_val + noise, y_val))
            results[name].append(np.mean(scores))

    return results
