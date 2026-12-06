from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, confusion_matrix

DATA = Path(__file__).resolve().parent / "data/ai4i2020.csv"
TARGET = "Machine failure"


def features(rows):
    torque = rows["Torque [Nm]"]
    rpm = rows["Rotational speed [rpm]"]
    wear = rows["Tool wear [min]"]
    return pd.DataFrame({
        "temperature_gap": rows["Process temperature [K]"] - rows["Air temperature [K]"],
        "rpm": rpm,
        "torque": torque,
        "wear": wear,
        "shaft_power": torque * rpm * (2 * np.pi / 60),
        "wear_load": torque * wear,
        "medium_type": rows["Type"].eq("M").astype(int),
        "high_type": rows["Type"].eq("H").astype(int),
    })


def evaluate():
    rows = pd.read_csv(DATA).sort_values("UDI")
    boundary = len(rows) * 4 // 5
    x = features(rows)
    y = rows[TARGET]
    model = RandomForestClassifier(n_estimators=160, min_samples_leaf=3, random_state=42, n_jobs=-1)
    model.fit(x.iloc[:boundary], y.iloc[:boundary])
    test = rows.iloc[boundary:].copy()
    test["Score"] = model.predict_proba(x.iloc[boundary:])[:, 1]
    return test, average_precision_score(test[TARGET], test["Score"])


def alert_counts(test, threshold):
    return confusion_matrix(test[TARGET], test["Score"] >= threshold, labels=[0, 1]).ravel()
