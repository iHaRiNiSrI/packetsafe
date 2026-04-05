import streamlit as st
import pandas as pd
from predict import predict

st.set_page_config(page_title="Anomaly Detector", layout="wide")

st.title("🚨 Network Anomaly Detection System")

st.write("""
This system detects unusual network behavior using Isolation Forest.
Upload a CSV file to identify anomalies.
""")

uploaded_file = st.file_uploader("📤 Upload CSV file", type=["csv"])

if uploaded_file is not None:
    try:
        # Preview
        preview = pd.read_csv(uploaded_file, nrows=100, encoding='latin1', low_memory=False)
        preview.columns = preview.columns.str.strip()

        st.subheader("📊 Data Preview (first 100 rows)")
        st.dataframe(preview)

    except Exception as e:
        st.error(f"Error reading file: {e}")

    if st.button("🚀 Run Detection"):
        try:
            # 🔥 IMPORTANT: reset file pointer
            uploaded_file.seek(0)

            df = pd.read_csv(uploaded_file, encoding='latin1', low_memory=False)
            df.columns = df.columns.str.strip()

            # Prediction
            result = predict(df)

            anomalies = result[result["Anomaly"] == -1]
            normal = result[result["Anomaly"] == 1]

            # Metrics
            col1, col2 = st.columns(2)
            col1.metric("✅ Normal", len(normal))
            col2.metric("🚨 Anomalies", len(anomalies))

            # Percentage
            total = len(result)
            percent = (len(anomalies) / total) * 100
            st.write(f"🚨 Anomaly Percentage: **{percent:.2f}%**")

            # Show important columns only
            selected_columns = [
                "Flow Duration",
                "Total Fwd Packets",
                "Flow Bytes/s",
                "Flow Packets/s",
                "Anomaly"
            ]

            available_cols = [col for col in selected_columns if col in result.columns]
            filtered = result[available_cols]

            # Show anomalies
            st.subheader("🚨 Detected Anomalies (Top 50)")
            st.dataframe(filtered[filtered["Anomaly"] == -1].head(50))

            # Chart
            st.subheader("📈 Anomaly Distribution")
            st.bar_chart(result["Anomaly"].value_counts())

            # Toggle view
            view = st.radio("Select View", ["Only Anomalies 🚨", "All Data (Sample)"])

            if view == "Only Anomalies 🚨":
                st.dataframe(filtered[filtered["Anomaly"] == -1])
            else:
                st.dataframe(filtered.head(100))

            # Download
            st.download_button(
                "⬇️ Download Results",
                data=result.to_csv(index=False),
                file_name="results.csv",
                mime="text/csv"
            )

            st.success("✅ Detection completed successfully!")

        except Exception as e:
            st.error(f"❌ Error during detection: {e}")