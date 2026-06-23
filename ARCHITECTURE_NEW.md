# Event Traffic Intelligence Platform - Architecture

## System Overview

The Event Traffic Intelligence Platform is a comprehensive system designed to forecast traffic impact, optimize resource allocation, and provide intelligent routing recommendations for city events.

### Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                 USER INTERFACE LAYER                         │
│          (Streamlit Multi-Page Web Application)              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ Dashboard │ Event │ Forecast │ Resources │ Routes │ ...  │ │
│  └──────────────────────┬──────────────────────────────────┘ │
└──────────────────────────┼──────────────────────────────────┘
                           │ HTTP Requests
┌──────────────────────────▼──────────────────────────────────┐
│                    API LAYER (FastAPI)                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ /forecast/event │ /resources │ /routes │ /whatif │ ...  │ │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────┘
                           │ Data Requests
┌──────────────────────────▼──────────────────────────────────┐
│              BUSINESS LOGIC LAYER                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Traffic Intelligence Engine                             │ │
│  │  ├─ Risk Classification                                 │ │
│  │  ├─ Resource Deployment                                │ │
│  │  ├─ Route Diversion Planning                           │ │
│  │  ├─ What-If Scenario Analysis                          │ │
│  │  ├─ Report Generation                                  │ │
│  │  └─ Live Monitoring Data                               │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────┘
                           │ Data Predictions
┌──────────────────────────▼──────────────────────────────────┐
│              MACHINE LEARNING LAYER                         │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Traffic Prediction Model                                │ │
│  │  └─ RandomForest Multi-Output Regressor                 │ │
│  │     • Traffic Volume Prediction                         │ │
│  │     • Average Speed Prediction                          │ │
│  │     • Congestion Level Prediction                       │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────┘
                           │ Feature Requests
┌──────────────────────────▼──────────────────────────────────┐
│            DATA PROCESSING LAYER                            │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Data Pipeline                                           │ │
│  │  ├─ CSV Loading                                         │ │
│  │  ├─ Data Transformation                                 │ │
│  │  ├─ Feature Engineering                                 │ │
│  │  ├─ Feature Scaling (StandardScaler)                    │ │
│  │  └─ Feature Selection                                   │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│            DATA STORAGE LAYER                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  • CSV Data Files                                        │ │
│  │  • Trained Models (PKL)                                  │ │
│  │  • Scalers                                               │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Frontend (Streamlit)
**File**: `src/app_main.py` + `src/pages/*`

**Responsibilities**:
- Multi-page user interface
- Event input collection
- Interactive visualizations
- Real-time data display
- Report generation and export

**Pages**:
```
Dashboard              → KPIs, Charts, City Map
Event Planning         → Event input form, Forecast trigger
Congestion Forecast    → Timeline, affected roads, What-If
Resource Allocation    → Zone-wise deployment table
Route Diversion        → Alternative routes with maps
Live Monitoring        → Real-time metrics, alerts
Analytics              → Historical trends, accuracy
Reports                → Report generation & download
```

### 2. Backend API (FastAPI)
**File**: `src/api_v2.py`

**Endpoints**:
```
GET  /health                          → System status
POST /api/forecast/event              → Traffic prediction
POST /api/resources/deployment        → Resource recommendations
POST /api/routes/diversion            → Diversion routes
POST /api/simulation/whatif           → Scenario analysis
POST /api/report/operational          → Report generation
GET  /api/monitoring/live             → Live metrics
GET  /api/analytics/historical        → Analytics data
```

**Features**:
- Request validation (Pydantic models)
- Error handling and HTTP responses
- Model loading and inference
- Integration with business logic layer

### 3. Data Models
**File**: `src/event_models.py`

**Models**:
```python
EventType              # Enum: Political Rally, Festival, Sports, Construction, Emergency
WeatherCondition      # Enum: Clear, Rainy, Foggy, Windy
RiskLevel             # Enum: LOW, MEDIUM, HIGH, CRITICAL
EventInput            # Input form data
TrafficPrediction     # Forecast output
ResourceRecommendation # Resource allocation
DiversionRoute        # Route suggestion
WhatIfScenario        # Scenario analysis results
```

### 4. Traffic Intelligence Engine
**File**: `src/traffic_intelligence.py`

**Core Functions**:
```python
classify_risk_level()              # Risk classification algorithm
generate_zone_deployment()         # Resource recommendations
generate_diversion_routes()        # Alternative routing
generate_emergency_recommendations()  # Emergency measures
calculate_peak_congestion_time()   # Timing predictions
calculate_expected_delay()         # Delay calculations
generate_what_if_scenario()        # Scenario analysis
get_affected_road_segments()       # Road impact mapping
```

**Logic Patterns**:
- Severity Score = Weighted combination of congestion & traffic volume
- Risk Classification = Threshold-based (severity > 75: CRITICAL, > 50: HIGH, > 25: MEDIUM, < 25: LOW)
- Resource Intensity = Proportional to congestion level (linear scaling)
- What-If Analysis = Attendance multiplier applied to congestion/volume/resources

### 5. ML Model
**File**: `src/model_training.py`

**Model Type**: RandomForest Multi-Output Regressor

**Outputs** (3 targets):
1. Traffic Volume (vehicles/hour)
2. Average Speed (km/h)
3. Congestion Level (0-100)

**Features** (~25-30):
- Temporal: Hour, Day of week, Month
- Cyclical: sin/cos encoded time features
- Categorical: Event type, Weather, Location (one-hot)
- Domain: Event attendance, Traffic history

**Training**:
- Train/Test split: 80/20
- Scaler: StandardScaler (fitted on training data)
- Evaluation: R² scores per output

### 6. Data Processing Pipeline
**File**: `src/data_processing.py`

**Flow**:
```
Raw CSV
  ↓
[is_violation_csv() Detection]
  ↓
[transform_violation_data() Aggregation]
  → Hourly aggregation by road segment
  → Violation count → Traffic volume proxy
  → Speed estimation
  → Congestion calculation
  ↓
[preprocess_data() Conditional Transform]
  ↓
[create_features() Feature Engineering]
  → Temporal encoding
  → Cyclical features
  → One-hot encoding
  ↓
[split_scale() Data Splitting & Scaling]
  ↓
ML Ready Data
```

### 7. Report Generation
**File**: `src/report_generator.py`

**Formats**:
- HTML (with CSS styling)
- Plain text (regex-stripped HTML)
- CSV (structured data)
- PDF (integration ready)

**Report Sections**:
1. Header (date, event name, location)
2. Event details
3. Traffic forecast summary cards
4. Affected roads list
5. Zone deployment table
6. Diversion routes table
7. Emergency recommendations
8. Footer with timestamp

## Data Flow

### Event Forecast Flow
```
User Input (EventInput)
  ↓
API /forecast/event endpoint
  ↓
Parse event time + duration
  ↓
Build feature DataFrame
  ↓
Preprocess + Feature engineering
  ↓
Model inference
  ↓
Traffic predictions (volume, speed, congestion)
  ↓
Estimate event impact (multiplier)
  ↓
Classify risk level (severity score)
  ↓
Get affected roads (location-based)
  ↓
Calculate delays (congestion-based)
  ↓
Return TrafficPrediction JSON
  ↓
Frontend renders forecast cards + charts
```

### Resource Deployment Flow
```
Congestion level + Traffic increase
  ↓
For each zone:
  → Apply intensity multiplier
  → Calculate officers (intensity × base)
  → Calculate barricades (intensity × base)
  → Set priority (congestion-based)
  ↓
Aggregate zone recommendations
  ↓
Return zone-wise deployment plan
  ↓
Frontend renders table + chart
```

### What-If Scenario Flow
```
Base attendance + What-If attendance
  ↓
Calculate multiplier (new / base)
  ↓
Apply multiplier to congestion
  ↓
Apply multiplier to volume
  ↓
Recalculate resources
  ↓
Calculate deltas vs base
  ↓
Return WhatIfScenario object
  ↓
Frontend shows changes side-by-side
```

## Technology Stack

### Frontend
- **Framework**: Streamlit 1.28.1
- **Charts**: Plotly 5.17.0
- **Data**: Pandas 2.0.3, NumPy 1.24.3

### Backend
- **Framework**: FastAPI 0.104.1
- **Server**: Uvicorn 0.24.0
- **Validation**: Pydantic 2.3.0

### ML/Data Science
- **Models**: Scikit-learn 1.3.0
- **Serialization**: Joblib 1.3.2
- **Processing**: Pandas, NumPy

### Infrastructure
- **Runtime**: Python 3.8+
- **Format**: REST API (JSON)

## Design Patterns

### 1. Multi-Output Regression
Problem: Predict multiple correlated outputs (volume, speed, congestion)
Solution: MultiOutputRegressor wrapper around RandomForestRegressor

### 2. Feature Engineering Pipeline
Problem: Raw data contains different types (temporal, categorical, numeric)
Solution: Conditional preprocessing + feature creation + standardization

### 3. Violation-to-Traffic Mapping
Problem: Police violation data doesn't directly represent traffic
Solution: Aggregate violations hourly by road → proxy for traffic volume

### 4. Risk Classification
Problem: Need to determine severity for resource allocation
Solution: Weighted severity score with thresholds for discrete risk levels

### 5. What-If Simulation
Problem: Understand impact of attendance changes
Solution: Attendance-based multiplier applied to predictions with delta calculation

### 6. Zone-Based Deployment
Problem: Need location-specific resource recommendations
Solution: Intensity-based multiplier applied uniformly across zones

## Error Handling

### Data Validation
```python
# Pydantic models validate input at API boundaries
EventInput(
    event_name: str              # Required
    event_type: EventType        # Enum validation
    location: str                # Required
    date: str                    # YYYY-MM-DD format
    start_time: str              # HH:MM format
    expected_attendance: int      # Positive integer
    latitude/longitude: float     # Coordinate bounds
)
```

### Model Inference
```python
# Try/catch around prediction
try:
    predictions = model.predict(X)
except Exception as e:
    raise HTTPException(status_code=400, detail=str(e))
```

## Performance Characteristics

### Model
- Training: ~5 minutes on CPU
- Inference: <100ms per event
- Model size: ~2-5 MB (joblib serialized)

### API
- Forecast endpoint: 50-150ms
- Resource allocation: 10-30ms
- Live monitoring: 20-50ms

### Frontend
- Page load: <1 second
- Chart rendering: <500ms
- Map rendering: <2 seconds

## Scaling Considerations

### Vertical Scaling
- Increase server RAM for larger datasets
- GPU acceleration for model training
- Multi-processing for batch predictions

### Horizontal Scaling
- Load balancing across API instances
- Caching predictions with Redis
- Database for persistent storage

### Data
- CSV import → Database migration
- Real-time data stream processing
- Incremental model updates

## Security Considerations

### API Security
- Input validation (Pydantic)
- CORS handling (if needed)
- Rate limiting (future)
- Authentication (future)

### Data Privacy
- No sensitive personal data stored
- Aggregated metrics only
- CSV data in workspace only

## Monitoring & Logging

### Current Status
- Health endpoint for system status
- Model loaded flag
- Error messages in responses

### Future Enhancements
- Structured logging
- Metrics collection
- Performance monitoring
- Alerting system

## Testing Strategy

### Unit Tests
- Test prediction model accuracy
- Validate feature engineering
- Check risk classification thresholds
- Test zone deployment calculations

### Integration Tests
- End-to-end API flow
- Frontend-API communication
- Report generation
- What-If scenario accuracy

### System Tests
- Load testing
- Stress testing with large events
- Real-time monitoring consistency
- Multi-user concurrent access

## Deployment

### Development
```bash
# Terminal 1: API
python -m uvicorn src.api_v2:app --reload --port 8000

# Terminal 2: Frontend
streamlit run src/app_main.py
```

### Production (Recommended)
```bash
# API: Gunicorn + Uvicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.api_v2:app

# Frontend: Streamlit Cloud or Docker
streamlit run src/app_main.py
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000 8501
CMD uvicorn src.api_v2:app --host 0.0.0.0 & streamlit run src/app_main.py
```

## Database Design (Future)

```sql
Events
├── id (PK)
├── name
├── type
├── location
├── date
├── start_time
├── end_time
├── expected_attendance
├── created_at

Forecasts
├── id (PK)
├── event_id (FK)
├── traffic_volume
├── congestion_level
├── average_speed
├── risk_level
├── created_at

Resources
├── id (PK)
├── forecast_id (FK)
├── zone
├── officers
├── barricades
├── vehicles

Reports
├── id (PK)
├── event_id (FK)
├── type
├── content
├── generated_at
```

## Configuration Management (Future)

```python
# config.py
class Config:
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    MODEL_PATH = 'models/traffic_model.pkl'
    
class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
```

---

**Version**: 1.0.0
**Last Updated**: 2024
**Architecture Pattern**: Layered with ML Integration
