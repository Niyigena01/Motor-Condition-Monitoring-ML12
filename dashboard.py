import streamlit as st
import mysql.connector
import pandas as pd
import serial
import joblib
import re
import time
from pathlib import Path

st.set_page_config(
    page_title="Motor Monitoring System",
    layout="wide"
)

st.title("Motor Condition Monitoring System")
st.sidebar.header("System Information")


def connect_database():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="",
        database="motor_project"
    )


try:
    with connect_database() as conn:
        st.sidebar.success("Database connected")

except mysql.connector.Error as e:
    st.error(f"Database connection failed: {e}")
    st.stop()


@st.cache_resource
def load_model():
    model_path = (
        Path(__file__).parent /
        "motor_condition_model.joblib"
    )

    return joblib.load(model_path)


try:
    model = load_model()
    st.sidebar.success("ML model loaded successfully")

    st.sidebar.write(
        "Model:", type(model).__name__
    )

except Exception as e:
    st.error(f"Model loading failed: {e}")
    st.stop()


if "esp" not in st.session_state:
    st.session_state.esp = None

if "running" not in st.session_state:
    st.session_state.running = False

if "serial_buffer" not in st.session_state:
    st.session_state.serial_buffer = b""

if "last_received" not in st.session_state:
    st.session_state.last_received = None


st.sidebar.header("ESP32 Connection")

port = st.sidebar.text_input(
    "Serial Port",
    "COM6",
    disabled=st.session_state.running
)

baudrate = st.sidebar.number_input(
    "Baud Rate",
    value=9600,
    step=1,
    disabled=st.session_state.running
)


if st.sidebar.button(
    "Start Monitoring",
    disabled=st.session_state.running
):
    try:
        st.session_state.esp = serial.Serial(
            port,
            int(baudrate),
            timeout=0.2
        )

        st.session_state.serial_buffer = b""
        st.session_state.last_received = None
        st.session_state.running = True

        st.rerun()

    except serial.SerialException as e:
        st.sidebar.error(f"ESP32 connection failed: {e}")


if st.sidebar.button(
    "Stop Monitoring",
    disabled=not st.session_state.running
):
    if st.session_state.esp is not None:
        st.session_state.esp.close()

    st.session_state.esp = None
    st.session_state.running = False

    st.rerun()


if st.session_state.running:
    st.sidebar.success("Monitoring Active")
else:
    st.sidebar.info("Monitoring Stopped")


def parse_data(line):

    pattern = (
        r"Tilt triggers in 10 s\s*=\s*(\d+)"
        r"\s*\|\s*Temperature\s*=\s*"
        r"(-?\d+(?:\.\d+)?)\s*°?\s*C"
    )

    match = re.fullmatch(pattern, line.strip())

    if match:
        tilt = int(match.group(1))
        temperature = float(match.group(2))

        return temperature, tilt

    return None


def save_reading(temperature, tilt):

    with connect_database() as conn:
        with conn.cursor() as cursor:

            sql = """
            INSERT INTO live_monitoring
            (temperature, tilt_triggers)
            VALUES (%s, %s)
            """

            cursor.execute(sql, (temperature, tilt))
            conn.commit()

            return cursor.lastrowid


def predict_condition(temperature, tilt):

    input_data = pd.DataFrame({
        "temperature_c": [temperature],
        "tilt_count_10s": [tilt]
    })

    start_time = time.perf_counter()

    prediction = model.predict(input_data)[0]

    confidence = None

    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba(
            input_data
        )[0]

        class_index = list(model.classes_).index(
            prediction
        )

        confidence = float(
            probabilities[class_index] * 100
        )

    end_time = time.perf_counter()

    inference_time = (
        end_time - start_time
    ) * 1000

    return (
        str(prediction).upper(),
        confidence,
        inference_time
    )


def save_prediction(
    reading_id,
    prediction,
    confidence,
    inference_time
):

    with connect_database() as conn:
        with conn.cursor() as cursor:

            sql = """
            UPDATE live_monitoring
            SET predicted_condition = %s,
                confidence = %s,
                inference_time_ms = %s
            WHERE reading_id = %s
            """

            cursor.execute(
                sql,
                (
                    prediction,
                    confidence,
                    inference_time,
                    reading_id
                )
            )

            conn.commit()


def get_history():

    with connect_database() as conn:
        with conn.cursor(dictionary=True) as cursor:

            cursor.execute("""
                SELECT *
                FROM live_monitoring
                ORDER BY reading_id DESC
                LIMIT 100
            """)

            return pd.DataFrame(cursor.fetchall())


def get_statistics():

    with connect_database() as conn:
        with conn.cursor(dictionary=True) as cursor:

            cursor.execute("""
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(
                        predicted_condition = 'STABLE'
                    ), 0) AS stable,
                    COALESCE(SUM(
                        predicted_condition = 'DISTURBED'
                    ), 0) AS disturbed
                FROM live_monitoring
            """)

            return cursor.fetchone()


@st.fragment(
    run_every="1s" if st.session_state.running else None
)
def live_dashboard():

    if st.session_state.running:

        try:
            esp = st.session_state.esp

            st.session_state.serial_buffer += esp.read_all()

            while b"\n" in st.session_state.serial_buffer:

                raw, remaining = (
                    st.session_state.serial_buffer.split(
                        b"\n", 1
                    )
                )

                st.session_state.serial_buffer = remaining

                line = raw.decode(
                    "utf-8",
                    errors="ignore"
                ).strip()

                data = parse_data(line)

                if data is not None:

                    temperature, tilt = data

                    st.session_state.last_received = (
                        time.monotonic()
                    )

                    reading_id = save_reading(
                        temperature,
                        tilt
                    )

                    prediction, confidence, inference_time = (
                        predict_condition(
                            temperature,
                            tilt
                        )
                    )

                    save_prediction(
                        reading_id,
                        prediction,
                        confidence,
                        inference_time
                    )

        except Exception as e:
            st.error(f"Monitoring error: {e}")


    try:
        df = get_history()
        stats = get_statistics()

    except mysql.connector.Error as e:
        st.error(f"Database error: {e}")
        return


    st.subheader("Real-Time Monitoring")

    if df.empty:
        st.info("Waiting for ESP32 sensor data")
        return

    latest = df.iloc[0]

    confidence = latest["confidence"]
    inference_time = latest["inference_time_ms"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Temperature",
        f"{latest['temperature']:.2f} °C"
    )

    col2.metric(
        "Tilt Triggers / 10 s",
        int(latest["tilt_triggers"])
    )

    col3.metric(
        "Prediction Confidence",
        f"{confidence:.2f}%"
        if pd.notna(confidence) else "N/A"
    )

    col4.metric(
        "Inference Time",
        f"{inference_time:.2f} ms"
        if pd.notna(inference_time) else "N/A"
    )

    st.caption(
        f"Last recorded at: {latest['recorded_at']}"
    )

    if not st.session_state.running:
        st.info(
            "Monitoring stopped — displaying stored data."
        )

    elif st.session_state.last_received is None:
        st.warning(
            "Waiting for new ESP32 measurements."
        )

    elif (
        time.monotonic() - st.session_state.last_received
    ) > 25:
        st.warning(
            "No new sensor data. Displayed readings may be outdated."
        )

    st.divider()

    st.subheader("Motor Condition")

    condition = latest["predicted_condition"]

    if condition == "STABLE":
        st.success("MOTOR CONDITION: STABLE")

    elif condition == "DISTURBED":
        st.error("MOTOR CONDITION: DISTURBED")

    else:
        st.warning("Motor condition unavailable")


    if pd.notna(confidence):

        st.write(
            f"Prediction Confidence: {confidence:.2f}%"
        )

        st.progress(float(confidence) / 100)

    else:
        st.caption("Prediction confidence unavailable")


    st.divider()

    st.subheader("Monitoring Statistics")

    total = int(stats["total"])
    stable = int(stats["stable"])
    disturbed = int(stats["disturbed"])

    classified = stable + disturbed

    disturbance_rate = (
        disturbed / classified * 100
        if classified > 0 else 0
    )

    s1, s2, s3, s4 = st.columns(4)

    s1.metric("Total Readings", total)

    s2.metric("Stable Readings", stable)

    s3.metric("Disturbed Readings", disturbed)

    s4.metric(
        "Disturbance Rate",
        f"{disturbance_rate:.2f}%"
    )


    st.divider()

    st.subheader("Real-Time Graphs")

    graph_data = df.sort_values("reading_id")

    graph_data["recorded_at"] = pd.to_datetime(
        graph_data["recorded_at"]
    )

    graph1, graph2 = st.columns(2)

    with graph1:

        st.write("Temperature Trend (°C)")

        st.line_chart(
            graph_data,
            x="recorded_at",
            y="temperature",
            color="#FF9900"
        )

    with graph2:

        st.write("Tilt Triggers Trend")

        st.line_chart(
            graph_data,
            x="recorded_at",
            y="tilt_triggers",
            color="#0099FF"
        )


    graph3, graph4 = st.columns(2)

    with graph3:

        st.write("Prediction Confidence (%)")

        st.line_chart(
            graph_data.dropna(subset=["confidence"]),
            x="recorded_at",
            y="confidence",
            color="#00CC66"
        )

    with graph4:

        st.write("Inference Time (ms)")

        st.line_chart(
            graph_data.dropna(
                subset=["inference_time_ms"]
            ),
            x="recorded_at",
            y="inference_time_ms",
            color="#9966FF"
        )


    st.divider()

    st.subheader("Motor Condition Distribution")

    condition_data = pd.DataFrame({
        "Condition": ["STABLE", "DISTURBED"],
        "Readings": [stable, disturbed]
    })

    st.bar_chart(
        condition_data,
        x="Condition",
        y="Readings"
    )


    st.divider()

    st.subheader("Prediction History")

    st.dataframe(
        df,
        hide_index=True,
        column_config={
            "confidence": st.column_config.NumberColumn(
                "Confidence (%)",
                format="%.2f"
            ),
            "inference_time_ms": st.column_config.NumberColumn(
                "Inference Time (ms)",
                format="%.2f"
            )
        }
    )


live_dashboard()
