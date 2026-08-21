from pathlib import Path
import json
import pickle
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PREPROCESSOR_PATH = ROOT / "ml" / "phase4_task1" / "preprocessing_pipeline.pkl"
MODEL_PATH = ROOT / "ml" / "phase4_task3" / "final_selection_artifact.pkl"

NUMERICAL_FEATURES = [
    "Distance_km_clean", "Duration_minutes", "Total_Stops_clean",
    "Passenger_Count_clean", "Days_Before_Departure_clean", "Departure_Year",
    "Departure_Month", "Departure_Day", "Departure_Hour", "Departure_Minute",
    "Arrival_Hour", "Arrival_Minute", "Departure_Hour_sin", "Departure_Hour_cos",
    "Departure_Month_sin", "Departure_Month_cos",
]
CATEGORICAL_FEATURES = [
    "Airline", "Route_engineered", "Travel_Class", "Season", "Weekday",
    "Aircraft_Type", "Booking_Channel",
]
MODEL_COLUMNS = NUMERICAL_FEATURES + CATEGORICAL_FEATURES
REQUIRED_COLUMNS = [
    "Source", "Destination", "Airline", "Travel_Class", "Season", "Weekday",
    "Aircraft_Type", "Booking_Channel", "Distance_km_clean", "Duration_minutes",
    "Total_Stops_clean", "Passenger_Count_clean", "Days_Before_Departure_clean",
    "Departure_Year", "Departure_Month", "Departure_Day", "Departure_Hour",
    "Departure_Minute", "Arrival_Hour", "Arrival_Minute",
]


def load_artifacts():
    if not PREPROCESSOR_PATH.exists():
        raise FileNotFoundError(f"Missing preprocessing artifact: {PREPROCESSOR_PATH}")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Missing final model artifact: {MODEL_PATH}")
    with PREPROCESSOR_PATH.open("rb") as file:
        preprocessor = pickle.load(file)
    with MODEL_PATH.open("rb") as file:
        model = pickle.load(file)
    return preprocessor, model


PREPROCESSOR, MODEL = load_artifacts()


def prepare_input(payload):
    if not isinstance(payload, dict):
        raise TypeError("Input must be a JSON object")
    frame = pd.DataFrame([payload])
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("Missing required fields: " + ", ".join(missing))
    for column in frame.columns:
        if frame[column].dtype == "object" or pd.api.types.is_string_dtype(frame[column]):
            frame[column] = frame[column].astype("string").fillna("Unknown")
    frame["Route_engineered"] = frame["Source"].astype(str) + " -> " + frame["Destination"].astype(str)
    frame["Departure_Hour_sin"] = np.sin(2 * np.pi * frame["Departure_Hour"] / 24.0)
    frame["Departure_Hour_cos"] = np.cos(2 * np.pi * frame["Departure_Hour"] / 24.0)
    frame["Departure_Month_sin"] = np.sin(2 * np.pi * (frame["Departure_Month"] - 1) / 12.0)
    frame["Departure_Month_cos"] = np.cos(2 * np.pi * (frame["Departure_Month"] - 1) / 12.0)
    numeric = frame[NUMERICAL_FEATURES].apply(pd.to_numeric, errors="coerce")
    bad_numeric = numeric.columns[numeric.isna().any()].tolist()
    if bad_numeric:
        raise ValueError("Numeric fields must contain valid numbers: " + ", ".join(bad_numeric))
    frame[NUMERICAL_FEATURES] = numeric
    return frame[MODEL_COLUMNS]


def predict_price(payload):
    transformed = PREPROCESSOR.transform(prepare_input(payload))
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    prediction = float(np.asarray(MODEL.predict(transformed), dtype=float)[0])
    if not np.isfinite(prediction) or prediction < 0:
        raise ValueError("Model returned an invalid price")
    return prediction


if __name__ == "__main__":
    try:
        payload = json.load(sys.stdin)
        print(json.dumps({"ok": True, "predictedPrice": predict_price(payload)}))
    except Exception as error:
        print(json.dumps({"ok": False, "error": str(error)}))
        sys.exit(1)
