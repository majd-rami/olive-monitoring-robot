from ultralytics import YOLO

# Load pretrained YOLOv8 classification model
model = YOLO("yolov8n-cls.pt")

# Train model
model.train(
    data="olive_dataset",
    epochs=30,
    imgsz=224,
    batch=16
)
