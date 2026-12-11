from ultralytics import YOLO

# Load trained model
model = YOLO("runs/classify/train/weights/best.pt")

# Predict image
results = model.predict("test.jpg")

# Show prediction
print("\nPrediction Results:")

# Get predicted class
predicted_class = results[0].names[results[0].probs.top1]

# Get confidence
confidence = results[0].probs.top1conf.item()

print(f"Predicted Disease: {predicted_class}")
print(f"Confidence: {confidence:.2f}")