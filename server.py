import json
import os
import threading
import time
import traceback
from flask import Flask, request
import requests
from ultralytics import YOLO

app = Flask(__name__)

# Load trained YOLO model
model = YOLO("runs/classify/train/weights/best.pt")

# Blynk Auth Token (set it as an environment variable, never commit the real token)
BLYNK_AUTH_TOKEN = os.environ.get("BLYNK_AUTH_TOKEN", "YOUR_BLYNK_TOKEN")

# Global memory for current sensor readings
latest_sensor_data = {"temp": 37.0, "hum": 67.0, "moist": 89.0}


def fetch_blynk_pin_value(pin_number, default_val):
    """Fetches threshold setting from Blynk slider widget with robust JSON parsing."""
    try:
        res = requests.get(
            f"https://sgp1.blynk.cloud/external/api/get?token={BLYNK_AUTH_TOKEN}&{pin_number}",
            timeout=2,
        )
        text = res.text.strip()

        # Parse JSON array/string format returned by Blynk (e.g., '["63"]' or '63')
        try:
            val = json.loads(text)
            if isinstance(val, list) and len(val) > 0:
                return float(val[0])
            return float(val)
        except Exception:
            clean_text = (
                text.replace("[", "").replace("]", "").replace('"', "").strip()
            )
            return float(clean_text)
    except Exception:
        return float(default_val)


def get_watering_recommendation(temp, hum, moist):
    """Calculates status using concise, Blynk-friendly string lengths."""
    try:
        moist_low = fetch_blynk_pin_value("v12", 30)
        moist_high = fetch_blynk_pin_value("v13", 70)
        temp_low = fetch_blynk_pin_value("v14", 15)
        temp_high = fetch_blynk_pin_value("v15", 35)
        hum_low = fetch_blynk_pin_value("v16", 30)
        hum_high = fetch_blynk_pin_value("v17", 80)

        # Primary Soil Moisture Evaluation
        if moist < moist_low:
            if temp > temp_high:
                return "Urgent Water!"
            return "Needs Water"
        elif moist > moist_high:
            return "Overwatered"

        # Environmental Warnings (Moisture is within range)
        if temp > temp_high:
            return "Heat Alert"
        elif temp < temp_low:
            return "Cold Alert"
        elif hum < hum_low:
            return "Air Dry"
        elif hum > hum_high:
            return "High Humidity"

        return "Optimal"

    except Exception:
        return "Sensor Error"


def realtime_slider_monitor():
    """Background thread that monitors slider movements and updates Blynk live."""
    last_pushed_status = ""
    print("[+] Live Slider Monitor Active (Polling Blynk Sliders Every 1.5s)")
    while True:
        try:
            current_status = get_watering_recommendation(
                latest_sensor_data["temp"],
                latest_sensor_data["hum"],
                latest_sensor_data["moist"],
            )

            if current_status != last_pushed_status:
                requests.get(
                    f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v11={current_status}"
                )
                print(
                    f"[⚡ Real-time Update] Status changed -> {current_status}"
                )
                last_pushed_status = current_status
        except Exception as e:
            print(f"[!] Monitor Loop Error: {e}")

        time.sleep(1.5)


@app.route("/")
def home():
    return "Olive Tree Health AI Server Running"


@app.route("/predict", methods=["POST"])
def predict():
    try:
        if "image" not in request.files:
            return {"error": "No image received"}, 400

        file = request.files["image"]
        filepath = "received.jpg"
        file.save(filepath)

        temp_str = request.form.get("temperature", "37")
        hum_str = request.form.get("humidity", "67")
        moist_str = request.form.get("moisture", "89")

        latest_sensor_data["temp"] = float(temp_str)
        latest_sensor_data["hum"] = float(hum_str)
        latest_sensor_data["moist"] = float(moist_str)

        watering_status = get_watering_recommendation(
            latest_sensor_data["temp"],
            latest_sensor_data["hum"],
            latest_sensor_data["moist"],
        )

        results = model.predict(filepath, verbose=False)
        predicted_class = results[0].names[results[0].probs.top1]
        confidence = results[0].probs.top1conf.item()
        conf_percentage = f"{round(confidence * 100)}%"

        print("\n[+] Incoming Telemetry & Image Received")
        print(f"    ├─ AI Prediction : {predicted_class} ({conf_percentage})")
        print(
            f"    ├─ Sensors       : {temp_str}°C Temp | {hum_str}% Hum | {moist_str}% Moisture"
        )
        print(f"    ├─ Status        : {watering_status}")

        public_image_url = ""
        try:
            with open(filepath, "rb") as img_file:
                upload_req = requests.post(
                    "https://catbox.moe/user/api.php",
                    data={"reqtype": "fileupload"},
                    files={"fileToUpload": img_file},
                    timeout=10,
                )
                public_image_url = upload_req.text.strip()
            print(f"    ├─ Image URL     : {public_image_url}")
        except Exception as upload_err:
            print(f"    ├─ Upload Warning: {upload_err}")

        requests.get(
            f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v1={predicted_class}"
        )
        requests.get(
            f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v2={conf_percentage}"
        )
        requests.get(
            f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v3={temp_str}"
        )
        requests.get(
            f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v4={hum_str}"
        )
        requests.get(
            f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v5={moist_str}"
        )
        requests.get(
            f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v11={watering_status}"
        )

        if public_image_url:
            requests.get(
                f"https://sgp1.blynk.cloud/external/api/update/property?token={BLYNK_AUTH_TOKEN}&pin=v6&urls={public_image_url}"
            )
            requests.get(
                f"https://sgp1.blynk.cloud/external/api/update?token={BLYNK_AUTH_TOKEN}&v6=1"
            )

        print("    └─ Status        : Blynk Dashboard Synced Successfully!\n")

        return {"status": "success", "disease": predicted_class}

    except Exception as server_error:
        print("\n[!] CRITICAL SERVER ERROR:")
        traceback.print_exc()
        return {"error": str(server_error)}, 500


if __name__ == "__main__":
    threading.Thread(target=realtime_slider_monitor, daemon=True).start()
    app.run(host="0.0.0.0", port=5002)