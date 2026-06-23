import sys
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from model_training import load_model, predict_next, classify_congestion, estimate_event_impact, optimize_resources
from data_processing import preprocess_data, create_features, get_feature_columns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / 'models' / 'traffic_model.pkl'

app = FastAPI(title='Police Violation Traffic Forecast API')
model_data = load_model(str(MODEL_PATH))
model = model_data['model']
scaler = model_data['scaler']


class EventForecastInput(BaseModel):
    timestamp: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    event_type: Optional[str] = 'None'
    event_attendance: Optional[int] = 0
    traffic_volume: Optional[float] = 0.0
    average_speed: Optional[float] = 0.0
    congestion_level: Optional[float] = 0.0


class ViolationForecastInput(BaseModel):
    created_datetime: str
    violation_type: Optional[str] = 'Violation'
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location: Optional[str] = None
    junction_name: Optional[str] = None
    police_station: Optional[str] = None


@app.post('/forecast/event')
def forecast_event(input_data: EventForecastInput):
    data = pd.DataFrame([input_data.dict()])
    data['timestamp'] = pd.to_datetime(data['timestamp'], errors='coerce')
    data = preprocess_data(data)
    data = create_features(data)
    feature_cols = model_data.get('feature_cols') or get_feature_columns(data)
    preds = predict_next(model, scaler, data, feature_cols)[0]
    impact = estimate_event_impact({
        'event_attendance': float(data['event_attendance'].iloc[0]),
        'event_flag': int(data['event_flag'].iloc[0]),
        'congestion_level': float(preds[2])
    })
    resources = optimize_resources(impact['traffic_increase_pct'], impact['severity_score'])
    return {
        'predicted_traffic_volume': float(preds[0]),
        'predicted_average_speed': float(preds[1]),
        'predicted_congestion_level': float(preds[2]),
        'congestion_category': classify_congestion(preds[2]),
        'impact_analysis': impact,
        'resource_recommendations': resources
    }


@app.post('/forecast/violation')
def forecast_violation(input_data: ViolationForecastInput):
    data = pd.DataFrame([input_data.dict()])
    data = data.rename(columns={'created_datetime': 'timestamp', 'junction_name': 'road_segment'})
    data['timestamp'] = pd.to_datetime(data['timestamp'], errors='coerce')
    data['event_type'] = data['violation_type'].fillna('Violation')
    data['event_attendance'] = 0
    data['traffic_volume'] = 0.0
    data['average_speed'] = 0.0
    data['congestion_level'] = 0.0
    data['road_segment'] = data['road_segment'].fillna(data['location']).fillna('unknown')
    data = preprocess_data(data)
    data = create_features(data)
    feature_cols = model_data.get('feature_cols') or get_feature_columns(data)
    preds = predict_next(model, scaler, data, feature_cols)[0]
    impact = estimate_event_impact({
        'event_attendance': float(data['event_attendance'].iloc[0]),
        'event_flag': int(data['event_flag'].iloc[0]),
        'congestion_level': float(preds[2])
    })
    resources = optimize_resources(impact['traffic_increase_pct'], impact['severity_score'])
    return {
        'predicted_traffic_volume': float(preds[0]),
        'predicted_average_speed': float(preds[1]),
        'predicted_congestion_level': float(preds[2]),
        'congestion_category': classify_congestion(preds[2]),
        'impact_analysis': impact,
        'resource_recommendations': resources
    }
