"""Makes the plots for the project.

This gets the training data from PostgreSQL and makes two plots: a heatmap of
the average z-score of each feature for each fault type, and a box plot of every
feature for each fault type.

The database must be running and the split must already be made before running this.
"""

from src.utils import setup
from src.models import models
from sklearn.metrics import classification_report
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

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
    # setup.create_tables()
    # setup.ttv_split()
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
    # print(training_df.iloc[:, [1,2,3,4,5,6,7]].columns)
    # y = training_df.iloc[:, [-1]].to_numpy()

    # testing_df = setup.get_table(table="val")
    # x_predict = testing_df.iloc[:, [1,2,3,4,5,6,7]].to_numpy()
    # y_actual = testing_df.iloc[:, [-1]].to_numpy()
    # y_predict = models.decision_tree(x,y, x_predict)
    # print(y_actual)
    # print(y_predict[:, np.newaxis])

    # print(y_actual - y_predict[:, np.newaxis])
    # Assuming 'df' is your DataFrame containing your 7 features and a 'Fault_Type' column
# 1. Melt the DataFrame into long format

    df_melted = pd.melt(
        training_df,
        id_vars=["Fault_Type"],  # Keep your target label
        value_vars=features,  # The 7 RF features
        var_name="Feature",
        value_name="Z_Score",
    )

    df_melted["Fault_Name"] = df_melted["Fault_Type"].map(fault_mapping)

    # 2. Set up the Seaborn plot
    plt.figure(figsize=(14, 7))
    class_report = classification_report(y_val, y_predict, target_names=list(fault_mapping.values()))

    # You can use sns.boxplot, sns.violinplot, or sns.stripplot here.
    # A boxplot is great for seeing the median and spread of Z-scores per feature per fault.
    sns.boxplot(
        data=df_melted,
        x="Feature",
        y="Z_Score",
        hue="Fault_Name",
        palette="Set2",
        showfliers=False,  # Set to True if you want to see outlier points
    )

    plt.title("Z-Score Distribution of RF Features Across Antenna Fault Types")
    plt.xlabel("RF Feature")
    plt.ylabel("Z-Score (Standard Deviations from Global Mean)")
    plt.xticks(rotation=45, ha="right")
    plt.legend(title="Fault Type", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()

    plt.show()
