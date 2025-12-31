from ultralytics import YOLO

if __name__ == '__main__':
    # Load a model
    model = YOLO("yolo11n.pt")  # load a pretrained model (recommended for training)

    # Train the model
    # using absolute path to data.yaml we modified
    results = model.train(data="f:/Projects/Helmet-Detection/data.yaml", epochs=10, imgsz=640)
