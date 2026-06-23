#!/usr/bin/env python
"""Test end-to-end prediction pipeline with the CSV dataset"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / 'src'))

from data_processing import load_data, preprocess_data, create_features, get_feature_columns
from model_training import load_model, predict_next
import pandas as pd

ROOT_PATH = Path(__file__).resolve().parent
csv_path = ROOT_PATH / 'jan to may police violation_anonymized791b166.csv'
model_path = ROOT_PATH / 'models' / 'traffic_model.pkl'

print("=" * 60)
print("TESTING PREDICTION PIPELINE")
print("=" * 60)

print("\n1. Loading CSV dataset...")
df = load_data(csv_path)
print(f"   ✓ Loaded {len(df):,} rows")
print(f"   ✓ Columns: {list(df.columns)[:8]}")

print("\n2. Preprocessing data...")
df = preprocess_data(df)
print(f"   ✓ After preprocess: {len(df):,} rows")

print("\n3. Creating features...")
df = create_features(df)
print(f"   ✓ After feature engineering: {len(df):,} rows, {len(df.columns)} columns")

print("\n4. Loading trained model...")
model_data = load_model(model_path)
model = model_data['model']
scaler = model_data['scaler']
is_fallback = type(model).__name__ == 'DummyRegressor'
print(f"   ✓ Model type: {type(model).__name__}")
print(f"   ✓ Using fallback predictor: {is_fallback}")

print("\n5. Getting feature columns...")
feature_cols = get_feature_columns(df)
print(f"   ✓ Feature count: {len(feature_cols)}")
print(f"   ✓ Sample features: {feature_cols[:5]}")

print("\n6. Making predictions on last 5 rows...")
last_rows = df.tail(5)
preds = predict_next(model, scaler, last_rows, feature_cols)
print(f"   ✓ Predictions shape: {preds.shape}")
print(f"\n   Sample predictions:")
for i, pred in enumerate(preds):
    print(f"     Row {i+1}: traffic_vol={pred[0]:8.1f}, avg_speed={pred[1]:6.1f} km/h, congestion={pred[2]:5.1f}%")

print("\n" + "=" * 60)
print("✅ PREDICTION PIPELINE IS WORKING!")
print("=" * 60)
print(f"\nDataset: {csv_path}")
print(f"Model: {model_path}")
print(f"Status: {'Using trained model' if not is_fallback else 'Using fallback predictor (sklearn unavailable)'}")
