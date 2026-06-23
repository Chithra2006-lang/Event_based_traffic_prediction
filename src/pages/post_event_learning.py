"""Post-Event Learning / Prediction Accuracy Dashboard"""

from session_init import init_session_state
init_session_state()

import streamlit as st
from datetime import datetime


def render_post_event_learning():
    st.markdown("# 🧠 Post-Event Learning: Prediction Accuracy")
    st.markdown(
        "Review prediction vs actual congestion and model performance after events"
    )

    st.markdown("---")

    # Example static values provided by user (can be replaced by real post-event data)
    col1, col2 = st.columns(2)

    with col1:
        predicted = st.number_input("Predicted Congestion (%)", value=82.0, step=0.1)
        actual = st.number_input("Actual Congestion (%)", value=78.0, step=0.1)

    with col2:
        error = abs(predicted - actual)
        accuracy = st.number_input("Model Accuracy (%)", value=95.0, step=0.1)

    st.markdown("---")

    st.markdown("### Summary")
    st.write(f"- Predicted Congestion: **{predicted:.1f}%**")
    st.write(f"- Actual Congestion: **{actual:.1f}%**")
    st.write(f"- Error: **{error:.1f}%**")
    st.write(f"- Model Accuracy: **{accuracy:.1f}%**")

    st.markdown("---")

    st.info(
        "You can update the Predicted/Actual numbers above to recompute Error.\n"
        "For production, wire this page to historical results to compute rolling accuracy metrics."
    )

    # Quick actions
    if st.button("📁 Export Summary", key="btn_export_summary"):
        content = (
            f"Predicted Congestion: {predicted:.1f}%\n"
            f"Actual Congestion: {actual:.1f}%\n"
            f"Error: {error:.1f}%\n"
            f"Model Accuracy: {accuracy:.1f}%\n"
            f"Generated: {datetime.now().isoformat()}\n"
        )
        st.download_button(
            label="Download Summary (txt)",
            data=content,
            file_name=f"post_event_accuracy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )

# Run page when this module is used as a Streamlit page
render_post_event_learning()