import pandas as pd
import joblib

model = joblib.load("model/model.pkl")
scaler = joblib.load("model/scaler.pkl")
features = joblib.load("model/features.pkl")

def predict(df):
    # Remove junk columns
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

    # 🔥 FIX: move inside function
    df.columns = df.columns.str.strip()
    # Normalize feature names
    features_clean = [f.strip() for f in features]

    # 🔥 SMART MATCHING
    mapped_features = {}

    for f in features_clean:
        for col in df.columns:
            if f in col:
                mapped_features[f] = col
                break

    print("Mapped features:", mapped_features)

    # 🚨 Check
    if len(mapped_features) < 3:
        raise ValueError("❌ Could not map required features from dataset")

    # Build dataframe
    df_selected = pd.DataFrame()

    for f in features_clean:
        if f in mapped_features:
            df_selected[f] = df[mapped_features[f]]
        else:
            df_selected[f] = 0

    df = df_selected

    # Clean
    df = df.replace([float('inf'), -float('inf')], 0)
    df = df.fillna(0)

    # Scale
    df_scaled = scaler.transform(df)

    # Predict
    preds = model.predict(df_scaled)

    df["Anomaly"] = preds

    return df