# AI- and IoT-Based Mobile Robot for Olive Plant Monitoring

Bachelor thesis project at the German Jordanian University (2026).
A low-cost mobile robot that classifies olive leaf diseases with a YOLOv8 model
and monitors soil and environmental conditions in real time through a Blynk dashboard.

## Features
- Leaf classification into 3 classes: Healthy, Olive Peacock Spot, Aculus olearius
- Temperature, humidity and soil moisture monitoring
- Servo-controlled soil probe that is lowered only for measurements
- Remote robot control and live dashboard via Blynk IoT
- Watering recommendations based on thresholds the user sets with sliders in Blynk

## System Architecture
- **ESP32:** motor control (L298N), DHT22 sensor, capacitive soil moisture sensor, MG996R servo
- **ESP32-CAM:** captures leaf images (1280x720 JPEG) and sends them to the server via HTTP POST
- **Flask server:** runs the YOLOv8 model, computes the watering status and updates the Blynk dashboard
- **Blynk dashboard:** robot control, sensor readings, captured image and classification result

## AI Model
- YOLOv8-nano classification model (`yolov8n-cls.pt`), fine-tuned with transfer learning
- Dataset: 3,399 olive leaf images (2,720 training / 679 validation)
- Input size 224x224, batch size 16, 30 epochs
- Validation accuracy per class: Healthy 95%, Aculus olearius 97%, Peacock Spot 98%

![Confusion Matrix](runs/classify/train/confusion_matrix_normalized.png)

## Watering Recommendation Logic
The server reads the threshold sliders from Blynk every 1.5 seconds in a background thread
and compares them with the latest sensor readings:

| Condition | Status shown in Blynk |
|---|---|
| Soil too dry and temperature too high | Urgent Water! |
| Soil too dry | Needs Water |
| Soil too wet | Overwatered |
| Temperature above / below range | Heat Alert / Cold Alert |
| Humidity below / above range | Air Dry / High Humidity |
| Everything within range | Optimal |

## Project Structure
```
main.py            # Trains the YOLOv8 classification model
predict.py         # Classifies a single test image
server.py          # Flask server: /predict endpoint + Blynk integration
network_test.py    # Sends a test image and sensor values to the server over the network
test_api.py        # Simple local test of the /predict endpoint
dataset_info.py    # Prints image counts per class and dataset size
runs/              # Training results and trained weights (best.pt)
robot_control/     # ESP32 firmware: robot movement via Blynk (L298N motor driver)
```

## How to Run
1. Install the requirements:
   ```
   pip install -r requirements.txt
   ```
2. Train the model (needs the dataset in `olive_dataset/` with `train` and `val` folders):
   ```
   python main.py
   ```
3. Set your Blynk token and start the server:
   ```
   set BLYNK_AUTH_TOKEN=your_token_here      (Windows)
   export BLYNK_AUTH_TOKEN=your_token_here   (macOS / Linux)
   python server.py
   ```
   The server runs on port 5002. The ESP32-CAM sends images to `http://<server-ip>:5002/predict`.
4. Open `robot_control/robot_control.ino` in Arduino IDE, fill in your Wi-Fi and Blynk details,
   and upload it to the ESP32. The robot is driven with Blynk buttons on virtual pins V7 to V10.

## Example
Leaf image with Olive Peacock Spot symptoms:

![Example leaf](test.jpg)

## Tech Stack
Python, Ultralytics YOLOv8, Flask, ESP32, ESP32-CAM, Arduino IDE, Blynk IoT

## Team
Majd Ammari, Mahmoud Alkhatib. Supervised by Eng. Dima Zeidan.
