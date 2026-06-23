import pickle
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.multioutput import MultiOutputRegressor
    from sklearn.preprocessing import LabelEncoder
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    SKLEARN_AVAILABLE = True
except Exception:
    SKLEARN_AVAILABLE = False
    warnings.warn(
        'scikit-learn is unavailable in this environment. Falling back to a lightweight predictor.',
        ImportWarning
    )

from data_processing import preprocess_data, create_features, build_training_data, get_feature_columns, split_scale


class DummyRegressor:
    def __init__(self, feature_cols: list[str] | None = None):
        self.feature_cols = feature_cols or []
        self.feature_importances_ = np.zeros(len(self.feature_cols), dtype=float)

    def predict(self, X: np.ndarray | pd.DataFrame) -> np.ndarray:
        if isinstance(X, pd.DataFrame):
            X = X.values
        if X.ndim == 1:
            X = X.reshape(1, -1)
        base = 100.0
        attendance_idx = None
        event_flag_idx = None
        congestion_idx = None
        if self.feature_cols:
            for idx, name in enumerate(self.feature_cols):
                if name == 'event_attendance':
                    attendance_idx = idx
                elif name == 'event_flag':
                    event_flag_idx = idx
                elif name == 'congestion_level':
                    congestion_idx = idx
        predictions = []
        for row in X:
            attendance = float(row[attendance_idx]) if attendance_idx is not None else 1000.0
            event_flag = float(row[event_flag_idx]) if event_flag_idx is not None else 0.0
            congestion = min(100.0, max(10.0, attendance * 0.001 + event_flag * 25.0))
            traffic_volume = max(50.0, base + attendance * 0.02 + event_flag * 20.0)
            average_speed = max(15.0, 60.0 - congestion * 0.35)
            predictions.append([traffic_volume, average_speed, congestion])
        return np.array(predictions)


class DummyScaler:
    def transform(self, X: pd.DataFrame | np.ndarray) -> np.ndarray:
        return X.values if isinstance(X, pd.DataFrame) else X


def train_models(df: pd.DataFrame, forecast_horizon: int = 1) -> tuple[Any, Any, list[str], Any, Any]:
    if not SKLEARN_AVAILABLE:
        raise ImportError('scikit-learn is unavailable. Training is disabled in this environment.')

    df = preprocess_data(df)
    df = create_features(df)
    df = build_training_data(df, forecast_horizon=forecast_horizon)
    feature_cols = get_feature_columns(df)
    target_cols = [c for c in df.columns if c.endswith(f'_target_{forecast_horizon}h')]
    X_train, X_test, y_train, y_test, scaler = split_scale(df, feature_cols, target_cols)

    model = MultiOutputRegressor(RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1))
    model.fit(X_train, y_train)
    return model, scaler, feature_cols, X_test, y_test


def evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    if not SKLEARN_AVAILABLE:
        return {}

    scores = {}
    for idx, target in enumerate(y_true.T):
        scores[f'target_{idx}_mae'] = mean_absolute_error(target, y_pred[:, idx])
        scores[f'target_{idx}_rmse'] = np.sqrt(mean_squared_error(target, y_pred[:, idx]))
        scores[f'target_{idx}_r2'] = r2_score(target, y_pred[:, idx])
    return scores


def predict_next(model: Any, scaler: Any, input_df: pd.DataFrame, feature_cols: list[str] | None = None) -> np.ndarray:
    if feature_cols is None or len(feature_cols) == 0:
        if hasattr(scaler, 'feature_names_in_'):
            feature_cols = list(scaler.feature_names_in_)
        elif hasattr(model, 'feature_names_in_'):
            feature_cols = list(model.feature_names_in_)
        else:
            feature_cols = get_feature_columns(input_df)

    input_df = input_df.copy()
    missing_cols = [col for col in feature_cols if col not in input_df.columns]
    if missing_cols:
        input_df = input_df.reindex(columns=feature_cols, fill_value=0)
    else:
        input_df = input_df[feature_cols]

    X_scaled = scaler.transform(input_df)
    return model.predict(X_scaled)


def save_model(model: Any, scaler: Any, output_dir: str, feature_cols: list[str] | None = None) -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    payload = {'model': model, 'scaler': scaler}
    if feature_cols is not None:
        payload['feature_cols'] = feature_cols
    with open(out / 'traffic_model.pkl', 'wb') as f:
        pickle.dump(payload, f)


def load_model(model_path: str) -> dict[str, Any]:
    fallback = {
        'model': DummyRegressor(),
        'scaler': DummyScaler(),
        'feature_cols': []
    }

    model_file = Path(model_path)
    if not model_file.exists():
        warnings.warn(f'Model file not found at {model_path}; using fallback predictor.', UserWarning)
        return fallback

    try:
        with open(model_file, 'rb') as f:
            payload = pickle.load(f)

        if not SKLEARN_AVAILABLE:
            warnings.warn(
                'scikit-learn is unavailable, but a model file exists. Using fallback predictor instead of the saved model.',
                UserWarning
            )
            return {
                'model': DummyRegressor(payload.get('feature_cols')),
                'scaler': DummyScaler(),
                'feature_cols': payload.get('feature_cols', [])
            }

        return payload
    except Exception as exc:
        warnings.warn(f'Unable to load saved model: {exc}. Using fallback predictor.', UserWarning)
        return fallback


def classify_congestion(congestion_value: float) -> str:
    if congestion_value >= 80:
        return 'Critical'
    if congestion_value >= 60:
        return 'High'
    if congestion_value >= 40:
        return 'Medium'
    return 'Low'


def estimate_event_impact(row: pd.Series) -> dict[str, Any]:
    traffic_increase = max(0, min(100, row.get('event_attendance', 0) / 1000 * 5 + row.get('event_flag', 0) * 15))
    severity_score = max(0, min(100, traffic_increase + row.get('congestion_level', 0) * 0.4 + row.get('event_flag', 0) * 10))
    return {
        'traffic_increase_pct': round(traffic_increase, 1),
        'severity_score': round(severity_score, 1),
        'impact_category': classify_congestion(severity_score)
    }


def optimize_resources(traffic_increase_pct: float, severity_score: float) -> dict[str, Any]:
    base_officers = 5
    officer_count = base_officers + int(np.ceil(severity_score / 15))
    barricades = int(np.ceil(traffic_increase_pct / 10))
    diversion_routes = ['Route A', 'Route B'] if severity_score >= 50 else ['Route A']
    signal_adjustment = min(40, int(np.ceil(severity_score / 5)))
    return {
        'recommended_traffic_officers': officer_count,
        'recommended_barricades': barricades,
        'recommended_diversions': diversion_routes,
        'signal_green_increase_pct': signal_adjustment,
    }


def explain_prediction(model: Any, feature_cols: list[str], input_row: pd.Series) -> dict[str, float]:
    importance = getattr(model, 'feature_importances_', None)
    if importance is None:
        return {}
    imps = dict(zip(feature_cols, importance))
    sorted_imps = dict(sorted(imps.items(), key=lambda x: x[1], reverse=True)[:10])
    return sorted_imps
