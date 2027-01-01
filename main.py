"""Runs the whole project, from the split to the plots.

This makes the train, test and val tables, scores the decision tree on the
validation set, and then tests how well each model handles noise. It makes three
plots: a heatmap of the average z-score of each feature for each fault type, a
picture of the decision tree, and the accuracy of each model as more noise is added.

The database must be running and the dataset must be loaded before running this.
"""

from src.utils import setup
from src.models import models, noise
from sklearn.metrics import classification_report
import matplotlib.pyplot as plt
import pandas as pd

import seaborn as sns

fault_mapping = {
    0: "Bad Connection",
    1: "Bending",
    2: "Broken Element",
    3: "Healthy",
    4: "Humidity",
    5: "Length Variation",
}

features = [
    "S11 (dB)",
    "VSWR",
    "Gain (dBi)",
    "Eff (%)",
    "BW (MHz)",
    "Z_Real (Ohms)",
    "Z_Imag (Ohms)",
]

if __name__ == "__main__":
    setup.create_tables()
    setup.ttv_split()
    df = setup.group_wise_comparison().rename(index=fault_mapping)

    plt.figure(figsize=(10, 6))
    sns.heatmap(df, annot=True, fmt=".2f", cmap="RdBu_r", center=0, linewidths=0.5, vmin=-2, vmax=2)
    plt.title("Mean Z-Score per Feature and Fault Type")
    plt.xlabel("RF Feature")
    plt.ylabel("Fault Type")
    plt.tight_layout()
    plt.savefig("data/results/feature_means.png", dpi=150)
    plt.show()

    training_df = setup.get_table(table="train")
    x = training_df[features].to_numpy()

    val_df = setup.get_table(table="val")

    y = training_df["Fault_Type"].to_numpy()
    x_val = val_df[features].to_numpy()
    y_val = val_df["Fault_Type"].to_numpy()

    fault_names = list(fault_mapping.values())

    y_predict = models.decision_tree(x, y, x_val)
    models.save_tree_plot(x, y, features, fault_names, "data/results/tree.png")

    class_report = classification_report(y_val, y_predict, target_names=fault_names)
    print(class_report)

    # Noise testing since the data is exceptionally clean
    levels = [0, 0.1, 0.25, 0.5, 0.75, 1.0]
    noisy_results = noise.noise_test(x, y, x_val, y_val, levels)
    print(noisy_results)

    noisy_df = pd.DataFrame(noisy_results, index=levels)
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=noisy_df, marker="o")
    plt.title("Model Accuracy vs. Noise Level")
    plt.xlabel("Noise Level (Std Dev)")
    plt.ylabel("Accuracy")
    plt.ylim(0, 1.05)
    plt.tight_layout()
    plt.savefig("data/results/noise_results.png", dpi=150)
    plt.show()
