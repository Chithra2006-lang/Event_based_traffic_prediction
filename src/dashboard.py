import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

from data_processing import load_data, preprocess_data, create_features, build_training_data, get_feature_columns
from model_training import load_model, predict_next, estimate_event_impact, optimize_resources, explain_prediction, classify_congestion


def render_dashboard(data_path: str, model_path: str):
    st.set_page_config(page_title='Police Violation Traffic Forecasting', layout='wide')
    st.title('Police Violation Traffic Impact Forecasting')
    st.markdown(
        'This dashboard uses police violation records as a proxy for local traffic impact. ' 
        'Violations are aggregated into time/road windows and mapped to traffic volume, speed, and congestion estimates.'
    )

    df = load_data(data_path)
    df = preprocess_data(df)
    df = create_features(df)
    st.sidebar.header('Model and Dataset Settings')
    horizon = st.sidebar.selectbox('Forecast horizon', ['1h', '3h', '24h'], index=0)
    event_filter = st.sidebar.text_input('Filter by event type or violation type', '')
    if event_filter:
        df = df[df['event_type'].str.contains(event_filter, case=False, na=False)]

    st.subheader('Dataset Overview')
    st.markdown(f'- **Source file:** `{data_path}`')
    st.markdown(f'- **Records after preprocessing:** {len(df):,}')
    col1, col2 = st.columns(2)
    with col1:
        st.write('Top Police Stations')
        st.bar_chart(df['police_station'].value_counts().head(10))
    with col2:
        st.write('Top Road Segments')
        st.bar_chart(df['road_segment'].value_counts().head(10))
    st.dataframe(df.head(20))

    fig_map = px.scatter_mapbox(
        df.dropna(subset=['latitude', 'longitude']),
        lat='latitude', lon='longitude', color='congestion_level', size='traffic_volume', zoom=10,
        mapbox_style='carto-positron', hover_data=['event_type', 'event_attendance', 'location', 'police_station']
    )
    st.plotly_chart(fig_map, use_container_width=True)

    st.subheader('Traffic Patterns')
    fig_heat = px.density_heatmap(
        df, x='hour', y='dayofweek', z='traffic_volume', nbinsx=24, nbinsy=7,
        labels={'dayofweek': 'Day of Week', 'hour': 'Hour'}
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    fig_violation = px.bar(
        df['event_type'].value_counts().reset_index().rename(columns={'index': 'violation_type', 'event_type': 'count'}).head(15),
        x='violation_type', y='count', title='Top Violation/Event Types'
    )
    fig_violation.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_violation, use_container_width=True)

    model_data = load_model(model_path)
    model = model_data['model']
    scaler = model_data['scaler']

    next_input = df.tail(1)
    feature_cols = model_data.get('feature_cols') or get_feature_columns(df)
    predictions = predict_next(model, scaler, next_input, feature_cols)
    pred_values = predictions[0]
    st.subheader('Forecast Summary')
    st.json({
        'traffic_volume': float(pred_values[0]),
        'average_speed': float(pred_values[1]),
        'congestion_level': float(pred_values[2]),
        'impact_category': classify_congestion(pred_values[2])
    })

    impact = estimate_event_impact({
        'event_attendance': float(next_input['event_attendance'].iloc[-1]),
        'event_flag': int(next_input['event_flag'].iloc[-1]),
        'congestion_level': float(pred_values[2])
    })
    resources = optimize_resources(impact['traffic_increase_pct'], impact['severity_score'])

    st.subheader('Event Impact Analysis')
    st.metric('Severity Score', impact['severity_score'])
    st.metric('Traffic Increase (%)', impact['traffic_increase_pct'])
    st.metric('Impact Category', impact['impact_category'])

    st.subheader('Recommended Resource Actions')
    st.write(resources)

    st.subheader('Explainable AI: Feature Importance')
    expl = explain_prediction(model, get_feature_columns(df), next_input.iloc[0])
    st.bar_chart(pd.DataFrame({'feature': list(expl.keys()), 'importance': list(expl.values())}).set_index('feature'))


if __name__ == '__main__':
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    default_data = PROJECT_ROOT / 'jan to may police violation_anonymized791b166.csv'
    default_model = PROJECT_ROOT / 'models' / 'traffic_model.pkl'
    render_dashboard(str(default_data), str(default_model))
