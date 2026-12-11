import requests

# Set explicitly to port 5002
url = "http://192.168.0.209:5002/predict"

# Open sample image binary
files = {"image": open("test.jpg", "rb")}

# Hardware sensor values sent to Blynk (V3, V4, V5)
sensor_data = {"temperature": "37", "humidity": "67", "moisture": "89"}

print("Firing test packet to processing server on port 5002...")
response = requests.post(url, files=files, data=sensor_data)

print("\nServer Acknowledgment:")
print(f"Status Code: {response.status_code}")
print(f"Response Payload: {response.text}")