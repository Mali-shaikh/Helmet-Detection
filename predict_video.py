from ultralytics import YOLO

if __name__ == '__main__':
    # Load the best model
    # Note: 'runs/detect/train/weights/best.pt' is the default path where YOLO saves the best model
    model = YOLO("best.pt")

    # Run inference on the source video
    # save=True will save the output video to 'runs/detect/predict'
    results = model.predict(source="Helmet1.mp4", save=True)

    print("Inference complete. Check runs/detect/predict for the output video.")
