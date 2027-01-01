import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

def get_models():
	return {"Baseline": DummyClassifier(),
			"Decision Tree": DecisionTreeClassifier(random_state=42),
			"KNN":KNeighborsClassifier()
			}

def noise_test(x_train, y_train, x_val, y_val, levels, repeats=20):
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