import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate_synthetic_traffic_data(output_path: str, days: int = 30, frequency_minutes: int = 60) -> None:
    np.random.seed(42)
    start = datetime.now() - timedelta(days=days)
    timestamps = [start + timedelta(minutes=i * frequency_minutes) for i in range(int(days * 24 * 60 / frequency_minutes))]

    road_segments = [
        'Stadium District',
        'Downtown Avenue',
        'Riverside Express',
        'Market Street',
        'Construction Corridor'
    ]

    event_types = ['Cricket Match', 'Concert', 'Festival', 'Parade', 'Construction', 'None']

    rows = []
    for ts in timestamps:
        road = np.random.choice(road_segments)
        is_event = np.random.rand() < 0.12
        event_type = np.random.choice(event_types[:-1]) if is_event else 'None'
        attendance = int(np.random.uniform(5000, 60000)) if is_event else 0
        base_volume = np.random.uniform(200, 900)
        hour = ts.hour
        dayofweek = ts.weekday()
        weekend_factor = 1.2 if dayofweek >= 5 else 1.0
        evening_factor = 1.3 if 16 <= hour <= 20 else 1.0

        event_factor = 1.0 + (attendance / 50000) * 0.7 if is_event else 1.0
        traffic_volume = base_volume * weekend_factor * evening_factor * event_factor
        avg_speed = np.clip(60 - (traffic_volume / 40) - (np.random.randn() * 3), 15, 70)
        congestion_level = np.clip((traffic_volume / 1000) * 80 + (1 - avg_speed / 70) * 20 + np.random.randn() * 5, 0, 100)

        rows.append({
            'timestamp': ts.isoformat(),
            'latitude': 12.95 + np.random.randn() * 0.03,
            'longitude': 77.60 + np.random.randn() * 0.03,
            'location': f'{road}, Bengaluru',
            'road_segment': road,
            'traffic_volume': round(traffic_volume, 1),
            'average_speed': round(avg_speed, 1),
            'congestion_level': round(congestion_level, 1),
            'event_type': event_type,
            'event_attendance': attendance,
            'weather_condition': np.random.choice(['Clear', 'Rain', 'Cloudy', 'Windy']),
            'special_event': event_type != 'None'
        })

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)


if __name__ == '__main__':
    generate_synthetic_traffic_data('traffic_events.csv', days=45, frequency_minutes=60)
    print('Synthetic traffic dataset generated at traffic_events.csv')
