import os
import argparse
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'src'))
from data_processing import load_data, is_violation_csv, transform_violation_data, preprocess_data, create_features, build_training_data, get_feature_columns
from model_training import train_models, save_model, evaluate_regression


def main():
    parser = argparse.ArgumentParser(description='Train the traffic forecasting model.')
    parser.add_argument('--data', default='traffic_events.csv', help='Path to CSV dataset')
    parser.add_argument('--model-dir', default='models', help='Directory to save trained model')
    args = parser.parse_args()

    df = load_data(args.data)
    if is_violation_csv(df):
        df = transform_violation_data(df)
    df = preprocess_data(df)
    df = create_features(df)
    df = build_training_data(df, forecast_horizon=1)
    feature_cols = get_feature_columns(df)
    target_cols = [c for c in df.columns if c.endswith('_target_1h')]

    model, scaler, feature_cols, X_test, y_test = train_models(df, forecast_horizon=1)
    predictions = model.predict(X_test)
    scores = evaluate_regression(y_test.values, predictions)
    print('Evaluation scores:', scores)
    save_model(model, scaler, args.model_dir, feature_cols)


if __name__ == '__main__':
    main()
