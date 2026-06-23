import pandas as pd
import numpy as np


def load_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    return df


def is_violation_csv(df: pd.DataFrame) -> bool:
    required = {'created_datetime', 'violation_type', 'latitude', 'longitude'}
    return required.issubset(set(df.columns))


def transform_violation_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['created_datetime'] = pd.to_datetime(df['created_datetime'], errors='coerce')
    df['road_segment'] = df['junction_name'].fillna(df['location']).fillna('unknown')
    df['event_type'] = df['violation_type'].fillna('Violation')
    df['event_attendance'] = 0
    df['violation_count'] = 1

    agg = df.groupby([pd.Grouper(key='created_datetime', freq='1h'), 'road_segment']).agg(
        latitude=('latitude', 'mean'),
        longitude=('longitude', 'mean'),
        location=('location', lambda x: x.dropna().iloc[0] if len(x.dropna()) > 0 else 'unknown'),
        violation_count=('violation_count', 'sum'),
        event_type=('event_type', lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'Violation'),
        police_station=('police_station', lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else 'unknown')
    ).reset_index()

    agg['timestamp'] = agg['created_datetime']
    agg['traffic_volume'] = np.clip(agg['violation_count'] * 18 + np.random.randn(len(agg)) * 4, 20, None)
    agg['average_speed'] = np.clip(55 - agg['violation_count'] * 0.35 - agg['timestamp'].dt.hour.map(lambda h: 5 if 8 <= h <= 10 or 17 <= h <= 19 else 0), 10, 65)
    agg['congestion_level'] = np.clip(agg['violation_count'] * 2.8 + (60 - agg['average_speed']) * 1.5, 5, 100)
    agg['event_flag'] = (agg['violation_count'] >= agg['violation_count'].quantile(0.90)).astype(int)
    agg['event_attendance'] = (agg['violation_count'] * 35).astype(int)
    agg['weather_condition'] = 'Unknown'
    agg['road_segment'] = agg['road_segment'].fillna('unknown')
    agg['location'] = agg['location'].fillna('unknown')
    agg['event_type'] = agg['event_type'].fillna('Violation')
    return agg[['timestamp', 'latitude', 'longitude', 'location', 'road_segment', 'traffic_volume', 'average_speed', 'congestion_level', 'event_type', 'event_attendance', 'weather_condition', 'event_flag']]


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    # Convert violation data into traffic-event data if needed
    if is_violation_csv(df):
        df = transform_violation_data(df)

    # Generate event features if missing
    if 'event_type' not in df.columns:
        df['event_type'] = df['event_name'].fillna('None') if 'event_name' in df.columns else 'None'
    if 'event_attendance' not in df.columns:
        df['event_attendance'] = df.get('attendance', np.nan)

    # Timestamp handling
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    else:
        df['timestamp'] = pd.to_datetime(df.get('created_datetime', pd.NaT), errors='coerce')

    df = df.sort_values('timestamp').reset_index(drop=True)

    # Feature engineering
    df['hour'] = df['timestamp'].dt.hour.fillna(0).astype(int)
    df['dayofweek'] = df['timestamp'].dt.dayofweek.fillna(0).astype(int)
    df['is_weekend'] = df['dayofweek'].isin([5, 6]).astype(int)
    df['month'] = df['timestamp'].dt.month.fillna(0).astype(int)
    df['event_flag'] = (~df['event_type'].isin(['None', 'none', np.nan])).astype(int)
    df['event_attendance'] = df['event_attendance'].fillna(0)
    df['road_segment'] = df.get('road_segment', df.get('location', 'unknown')).fillna('unknown')

    # Clean numeric signals
    for col in ['traffic_volume', 'average_speed', 'congestion_level']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Impute missing numeric values
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

    # Remove obvious outliers by winsorizing
    for col in ['traffic_volume', 'average_speed', 'congestion_level']:
        if col in df.columns:
            lower = df[col].quantile(0.01)
            upper = df[col].quantile(0.99)
            df[col] = df[col].clip(lower, upper)

    return df


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['trend'] = np.arange(len(df))
    df['week_of_year'] = df['timestamp'].dt.isocalendar().week.astype(int)
    df['day_of_month'] = df['timestamp'].dt.day.astype(int)
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
    df['dow_sin'] = np.sin(2 * np.pi * df['dayofweek'] / 7)
    df['dow_cos'] = np.cos(2 * np.pi * df['dayofweek'] / 7)
    event_type_dummies = pd.get_dummies(df['event_type'].fillna('None'), prefix='event')
    weather_dummies = pd.get_dummies(df['weather_condition'].fillna('Unknown'), prefix='weather') if 'weather_condition' in df.columns else pd.DataFrame()
    road_dummies = pd.get_dummies(df['road_segment'].fillna('unknown'), prefix='road') if 'road_segment' in df.columns else pd.DataFrame()
    df = pd.concat([df, event_type_dummies, weather_dummies, road_dummies], axis=1)
    return df


def build_training_data(df: pd.DataFrame, forecast_horizon: int = 1) -> pd.DataFrame:
    df = df.copy()
    targets = ['traffic_volume', 'average_speed', 'congestion_level']
    for target in targets:
        if target in df.columns:
            df[f'{target}_target_{forecast_horizon}h'] = df[target].shift(-forecast_horizon)
    df = df.dropna(subset=[f'{t}_target_{forecast_horizon}h' for t in targets if f'{t}_target_{forecast_horizon}h' in df.columns])
    return df


from pandas.api.types import is_numeric_dtype

def get_feature_columns(df: pd.DataFrame) -> list[str]:
    excluded = ['id', 'timestamp', 'location', 'road_segment', 'traffic_volume', 'average_speed', 'congestion_level', 'event_type']
    return [c for c in df.columns if c not in excluded
            and not c.endswith('_target_1h')
            and not c.endswith('_target_3h')
            and not c.endswith('_target_24h')
            and is_numeric_dtype(df[c])]


def split_scale(df: pd.DataFrame, feature_cols: list[str], target_cols: list[str]) -> tuple:
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler

    X = df[feature_cols]
    y = df[target_cols]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    return X_train_scaled, X_test_scaled, y_train, y_test, scaler
