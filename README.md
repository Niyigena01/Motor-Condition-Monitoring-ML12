# Real-Time Motor Condition Monitoring and Fault Detection Using Machine Learning

## 1. Project Overview

This project presents an intelligent motor condition monitoring system that integrates ESP32, machine learning, MySQL and Streamlit to detect abnormal motor operating conditions in real time.

The system collects sensor measurements, processes the acquired data and uses a trained machine learning model to classify the motor condition as normal or faulty. The monitoring dashboard displays real-time measurements, prediction results, confidence scores and historical trends.

## 2. Project Objectives

- Collect real-time motor condition data using ESP32.
- Store and manage sensor measurements using MySQL.
- Perform data preprocessing and exploratory data analysis.
- Train and compare different machine learning classification algorithms.
- Evaluate and select a suitable machine learning model.
- Detect abnormal motor operating conditions in real time.
- Develop an interactive monitoring dashboard using Streamlit.

## 3. Hardware Requirements

- ESP32 microcontroller
- DHT11 temperature sensor
- Tilt sensor for disturbance detection
- Electric motor
- Connecting wires
- USB communication cable
- Computer

## 4. Software and Technologies

- Python
- Arduino IDE
- Jupyter Notebook
- MySQL
- XAMPP and phpMyAdmin
- Streamlit
- Scikit-learn
- Pandas
- Matplotlib
- Joblib
- PySerial

## 5. System Architecture

The system operates through the following stages:

1. Sensor data acquisition using ESP32.
2. Serial communication between ESP32 and Python.
3. Sensor data processing.
4. Motor condition prediction using the trained machine learning model.
5. Data storage in the MySQL database.
6. Real-time visualization using the Streamlit dashboard.

## 6. Dataset and Preprocessing

The dataset contains sensor measurements collected under normal and disturbed motor operating conditions.

The data preprocessing stage includes:

- Checking missing values
- Checking duplicate records
- Outlier detection
- Feature selection
- Data visualization
- Training and testing dataset separation
- Feature scaling where required

The classification labels are:

| Class | Motor Condition |
|---|---|
| 0 | Normal |
| 1 | Fault |

## 7. Machine Learning Algorithms

The following classification algorithms are considered in this project:

- Logistic Regression
- Decision Tree Classifier
- Random Forest Classifier
- Support Vector Machine (SVM)

## 8. Model Evaluation

The machine learning models are evaluated using the following performance metrics:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC score
- Confusion matrix
- Classification report

The selected trained model is saved using Joblib for real-time motor condition prediction.

## 9. Dashboard Features

The Streamlit dashboard provides:

- Real-time sensor measurements
- Motor condition classification
- Prediction confidence
- Historical data visualization
- Normal and fault condition indicators
- MySQL database integration

## 10. Repository Structure

| File | Description |
|---|---|
| ai_project.ino | ESP32 programming and sensor data acquisition |
| test_model.ipynb | Data preprocessing, model training and evaluation |
| dashboard.py | Real-time monitoring dashboard |
| motor_dataset.csv | Motor condition dataset |
| motor_condition_model.joblib | Saved machine learning model |
| motor_project (1).sql | MySQL database structure |
| requirement.txt | Required Python libraries |
| README.md | Project documentation |

## 11. Installation and Execution

### Install Python Libraries

Run the following command in the project directory:

    pip install -r requirement.txt

### Configure the Database

1. Start Apache and MySQL using XAMPP.
2. Open phpMyAdmin.
3. Create a database named motor_project.
4. Import the provided SQL file.
5. Configure the local database connection in the Python code.

### Configure ESP32

1. Open ai_project.ino using Arduino IDE.
2. Select the appropriate ESP32 board and communication port.
3. Upload the program to ESP32.
4. Connect the sensors and verify serial communication.
5. Configure the corresponding COM port in Python.

### Run the Dashboard

Execute the following command:

    streamlit run dashboard.py

Open the local URL displayed in the terminal to access the monitoring dashboard.

## 12. Industrial Applications

- Industrial motor condition monitoring
- Automated fault detection
- Predictive maintenance research
- Smart manufacturing systems
- Industrial IoT applications
- Equipment performance monitoring

## 13. Future Improvements

- Integration of industrial vibration sensors.
- Collection of larger and more diverse datasets.
- Detection of multiple motor fault categories.
- Integration with industrial PLC and SCADA systems.
- Remote monitoring and automatic maintenance notifications.

## 14. Project Demonstration

YouTube demonstration link: https://www.youtube.com/watch?v=lrCvkVXT0bE

## 15. Author

NIYIGENA Dieudonne Antoine,
IHOZO UTETE Melissa,
NIYONSABA Mource,
NIYOMUKIZA Mechack,

Bachelor of Technology in Mechatronics Technology

Rwanda Polytechnic – Tumba College

Academic Year: 2026–2027

Academic Project: Artificial Intelligence in Mechatronics**

