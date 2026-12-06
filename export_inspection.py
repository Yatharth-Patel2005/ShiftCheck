"""Build the explainable, single-reading check used by the maintenance desk."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier

from model import DATA, TARGET

columns = ["Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]"]
data = pd.read_csv(DATA).sort_values("UDI")
x = data[columns].copy()
x["Temperature rise [K]"] = (data["Process temperature [K]"] - data["Air temperature [K]"]).round(1)
cut = len(data) * 4 // 5
tree = DecisionTreeClassifier(max_depth=6, min_samples_leaf=18, random_state=42)
tree.fit(x.iloc[:cut], data[TARGET].iloc[:cut])
structure = tree.tree_
leaf_ids = tree.apply(x.iloc[:cut])
nodes = []
for i in range(structure.node_count):
    if structure.children_left[i] == -1:
        labels = data[TARGET].iloc[:cut][leaf_ids == i]
        nodes.append({"n": len(labels), "fail": int(labels.sum())})
    else:
        nodes.append({"field": int(structure.feature[i]), "limit": float(structure.threshold[i]),
                      "left": int(structure.children_left[i]), "right": int(structure.children_right[i])})

scores = tree.predict_proba(x.iloc[cut:])[:, 1]
actual = data[TARGET].iloc[cut:].to_numpy().astype(bool)
alert = scores >= .35
examples = []
for mask in ((~actual) & (scores < .05), actual & (scores >= .6)):
    pos = np.flatnonzero(mask)[0] + cut
    examples.append(x.iloc[pos].tolist())
model = {"nodes": nodes, "examples": examples, "cutoff": .35,
         "ranges": [[float(x[c].min()), float(x[c].max())] for c in x],
         "tested": len(scores), "failures": int(actual.sum()), "caught": int((alert & actual).sum()),
         "falseAlerts": int((alert & ~actual).sum())}
Path(__file__).with_name("public").joinpath("inspection.json").write_text(json.dumps(model) + "\n")
print({k:v for k,v in model.items() if k != 'nodes'})
