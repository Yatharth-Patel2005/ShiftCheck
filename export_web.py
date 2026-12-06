"""Refresh the scored readings shipped with the static Vercel dashboard."""
import json
from pathlib import Path

from model import TARGET, evaluate

columns = ["UDI", "Type", "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]", "Score", TARGET]
test, precision = evaluate()
snapshot = {
    "averagePrecision": float(precision),
    "columns": columns,
    "rows": test[columns].sort_values(["Score", "UDI"], ascending=[False, True]).values.tolist(),
}
destination = Path(__file__).resolve().parent / "public" / "readings.json"
destination.write_text(json.dumps(snapshot, separators=(",", ":"), allow_nan=False) + "\n")
