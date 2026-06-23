# Quick Start Guide - Event Traffic Intelligence Platform

## 5-Minute Setup

### Step 1: Install Dependencies
```bash
cd "c:\Users\Chithra\Documents\Theme2"
pip install -r requirements.txt
```

### Step 2: Train the Model (First Time Only)
```bash
python train.py --data "jan to may police violation_anonymized791b166.csv"
```

Expected output:
```
Loading data from: jan to may police violation_anonymized791b166.csv
Detected as violation CSV data
Transforming violation data to traffic features...
Creating features...
Training model...
Model training completed!
R² Scores:
  - Traffic Volume: -2.20
  - Average Speed: -1.55
  - Congestion Level: -0.76
Model saved to: models/traffic_model.pkl
```

### Step 3: Start the Application

**Option A: Streamlit Only (Simplest)**
```bash
streamlit run src/app_main.py
```
- Opens at http://localhost:8501
- Uses simulated data

**Option B: Full Stack (Recommended)**

Terminal 1 - Start API:
```bash
python -m uvicorn src.api_v2:app --reload --port 8000
```

Terminal 2 - Start Dashboard:
```bash
streamlit run src/app_main.py
```

Both open automatically:
- Dashboard: http://localhost:8501
- API Docs: http://localhost:8000/docs

## First Time Usage

### 1. View Dashboard
- Opens automatically in browser
- Shows overview KPIs, charts, and city map

### 2. Create an Event Forecast
- Click "📝 Event Planning" in sidebar
- Fill in event details:
  - Event Name: "City Marathon 2024"
  - Type: "Sports Event"
  - Location: "Downtown"
  - Date: Pick a date
  - Time: 09:00 - 13:00
  - Attendance: 25,000
  - Weather: "Clear"
- Click "🚀 Generate Forecast"

### 3. View Forecast Results
- Navigate to "📈 Congestion Forecast"
- See predicted congestion, risk level, affected roads
- Use What-If Simulator to adjust attendance

### 4. Resource Planning
- Go to "👥 Resource Allocation"
- See zone-wise officer and barricade counts
- Download CSV deployment plan

### 5. Route Planning
- Visit "🛣️ Route Diversion"
- See alternative routes with time savings
- Understand traffic reduction per route

### 6. Live Monitoring
- Go to "📡 Live Monitoring"
- View real-time traffic metrics
- Check incident alerts

### 7. Reports
- Click "📋 Reports"
- Generate operational plan
- Download as PDF/HTML/CSV

## Core Features in 60 Seconds

### Dashboard (Page 1)
```
🎯 Active Events: 3
🔴 Congestion Zones: 5
👮 Officers Required: 42
📈 Traffic Increase: 34.2%
⚠️ Risk Areas: 8 (Critical: 2)

Charts:
- Traffic Trend (24h)
- Congestion Forecast (6h)
- Event Comparison
- Resource Summary
- City Map with color-coded roads
```

### Event Planning (Page 2)
```
Input Form:
├─ Event Name
├─ Event Type (dropdown: Rally, Festival, Sports, etc.)
├─ Location
├─ Date Picker
├─ Time Pickers (Start/End)
├─ Expected Attendance
└─ Weather Selector

Output:
├─ Traffic Volume
├─ Congestion Level
├─ Risk Level
├─ Traffic Increase %
├─ Expected Delay (minutes)
└─ Affected Roads
```

### What-If Simulator
```
Base Attendance: 25,000
What-If Attendance: [Slider 12,500 - 62,500]

Auto-calculates:
• New Congestion Level
• New Officers Needed
• New Barricades Needed
• Updated Delays
```

## API Examples

### Forecast Event
```bash
curl -X POST "http://localhost:8000/api/forecast/event" \
  -H "Content-Type: application/json" \
  -d '{
    "event_name": "City Marathon",
    "event_type": "Sports Event",
    "location": "Downtown",
    "date": "2024-02-15",
    "start_time": "09:00",
    "end_time": "13:00",
    "expected_attendance": 25000,
    "weather_condition": "Clear",
    "latitude": 40.7128,
    "longitude": -74.0060
  }'
```

### Get Resources
```bash
curl -X POST "http://localhost:8000/api/resources/deployment" \
  -H "Content-Type: application/json" \
  -d '{
    "congestion_level": 75,
    "traffic_increase": 35,
    "affected_zones": ["Zone A", "Zone B", "Zone C"]
  }'
```

### What-If Analysis
```bash
curl -X POST "http://localhost:8000/api/simulation/whatif" \
  -H "Content-Type: application/json" \
  -d '{
    "base_attendance": 25000,
    "what_if_attendance": 35000,
    "traffic_forecast": {
      "predicted_traffic_volume": 3500,
      "predicted_average_speed": 32,
      "predicted_congestion_level": 68
    }
  }'
```

## Common Tasks

### Change Event Type
Edit `src/event_models.py`:
```python
class EventType(str, Enum):
    POLITICAL_RALLY = "Political Rally"
    FESTIVAL = "Festival"
    SPORTS_EVENT = "Sports Event"
    CONSTRUCTION = "Construction"
    EMERGENCY = "Emergency"
    CONFERENCE = "Conference"  # Add new
    OTHER = "Other"
```

### Adjust Risk Thresholds
Edit `src/traffic_intelligence.py`:
```python
def classify_risk_level(congestion_level, traffic_volume, attendance):
    severity_score = (congestion_level * 0.5 + 
                     (traffic_volume / 100) * 0.3 + 
                     (attendance / 10000) * 0.2)
    
    if severity_score >= 75:  # Change thresholds here
        return RiskLevel.CRITICAL
    # ... etc
```

### Modify Resource Multipliers
Edit `src/traffic_intelligence.py`:
```python
def generate_zone_deployment(congestion_level, traffic_increase, affected_zones):
    intensity = congestion_level / 100
    officers = int(15 * intensity)  # Change 15 to adjust
    barricades = int(4 * intensity)  # Change 4 to adjust
    # ... etc
```

## Troubleshooting

### Issue: "Could not load model"
```
Solution: Run training first
python train.py --data "jan to may police violation_anonymized791b166.csv"
```

### Issue: "Port 8000 already in use"
```
Solution: Use different port
python -m uvicorn src.api_v2:app --port 8001
```

### Issue: "Port 8501 already in use"
```
Solution: Use different port
streamlit run src/app_main.py --server.port 8502
```

### Issue: "ModuleNotFoundError"
```
Solution: Install requirements
pip install -r requirements.txt
```

### Issue: "Streamlit can't find pages"
```
Solution: Ensure you're in correct directory
cd "c:\Users\Chithra\Documents\Theme2"
```

## Project Structure
```
Theme2/
├── src/
│   ├── app_main.py              # 🎯 Start here (Streamlit)
│   ├── api_v2.py                # 🔌 API Server
│   ├── pages/
│   │   ├── dashboard.py
│   │   ├── event_planning.py
│   │   ├── congestion_forecast.py
│   │   ├── resource_allocation.py
│   │   ├── route_diversion.py
│   │   ├── live_monitoring.py
│   │   ├── analytics.py
│   │   └── reports.py
│   ├── event_models.py          # 📋 Data models
│   ├── traffic_intelligence.py  # 🧠 Core logic
│   ├── data_processing.py       # 📊 Data pipeline
│   ├── model_training.py        # 🤖 ML models
│   ├── report_generator.py      # 📄 Reports
│   └── train.py                 # ⚙️  Training script
├── models/
│   └── traffic_model.pkl        # Trained model
├── requirements.txt             # Dependencies
├── README.md                    # Full documentation
└── QUICKSTART.md               # This file
```

## Next Steps

1. **Explore Pages**: Visit each page to understand features
2. **Create Events**: Generate forecasts for different scenarios
3. **Customize Logic**: Adjust thresholds and parameters
4. **Integrate Data**: Connect real traffic APIs
5. **Deploy**: Move to production environment

## Support

For detailed documentation, see:
- README.md - Complete guide
- ARCHITECTURE.md - Technical architecture
- API Docs - http://localhost:8000/docs (when API running)

---

**Ready to go!** 🚀

Start with: `streamlit run src/app_main.py`
