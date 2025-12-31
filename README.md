# 🪖 Helmet Detection System

An advanced AI-powered helmet detection system built with YOLOv11 and Streamlit. This application can detect **Helmets**, **Heads (without helmets)**, and **Persons** in images and videos with high accuracy.

![Helmet Detection](https://img.shields.io/badge/YOLO-v11-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red) ![Python](https://img.shields.io/badge/Python-3.8+-green)

## ✨ Features

### 🖼️ Image Detection
- Upload and analyze single images
- Real-time object detection with bounding boxes
- Detailed statistics and confidence scores
- Interactive charts and visualizations

### 🎥 Video Detection
- Process videos frame-by-frame
- Real-time progress tracking with ETA
- Frame skipping for faster processing
- Download processed videos with annotations
- Comprehensive video statistics

### 📦 Batch Processing
- Upload and process multiple images simultaneously
- Grid view of all results
- Export detection results to CSV
- Aggregate statistics across all images

### 📷 Webcam Detection
- Real-time detection using your webcam
- Instant capture and analysis
- Live statistics display

### 📊 Advanced Analytics
- Detection count by class
- Confidence score distribution
- Real-time FPS monitoring
- Detailed per-detection breakdown

### 🎨 Modern UI/UX
- Premium dark theme with glassmorphism effects
- Smooth animations and transitions
- Responsive design
- Interactive visualizations with Plotly

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Webcam (optional, for webcam detection)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd Helmet-Detection
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

## 📁 Project Structure

```
Helmet-Detection/
├── app.py                  # Main Streamlit application
├── utils.py                # Utility functions for processing
├── train.py                # Model training script
├── predict_video.py        # Standalone video prediction script
├── best.pt                 # Trained YOLO model weights
├── data.yaml               # Dataset configuration
├── requirements.txt        # Python dependencies
├── .streamlit/
│   └── config.toml        # Streamlit configuration
├── dataset/               # Training dataset (YOLO format)
└── README.md              # This file
```

## 🎯 Model Information

- **Architecture:** YOLOv11n (nano variant)
- **Classes:** 3 (Head, Helmet, Person)
- **Training:** 10 epochs on custom dataset
- **Input Size:** 640x640
- **Framework:** Ultralytics YOLO

### Model Performance
The model was trained on a custom dataset with the following classes:
- **Helmet:** Person wearing a helmet
- **Head:** Person's head without a helmet
- **Person:** Full person detection

## 🔧 Configuration

### Adjusting Confidence Threshold
Use the sidebar slider to adjust the confidence threshold (default: 0.25). Higher values will show only high-confidence detections.

### Video Processing Options
- **Frame Skip:** Skip frames for faster processing (useful for long videos)
- **Save Output:** Toggle to save the processed video

## 📊 Usage Examples

### Single Image Detection
1. Navigate to the "🖼️ Image Detection" tab
2. Upload an image (JPG, JPEG, or PNG)
3. Click "🔍 Detect Objects"
4. View results with statistics and charts

### Video Processing
1. Navigate to the "🎥 Video Detection" tab
2. Upload a video (MP4, AVI, MOV, or MKV)
3. Adjust processing options if needed
4. Click "🎬 Process Video"
5. Download the processed video when complete

### Batch Processing
1. Navigate to the "📦 Batch Processing" tab
2. Upload multiple images
3. Click "🚀 Process All Images"
4. View results in grid format
5. Download CSV with all detection results

## 🎓 Training Your Own Model

To train the model on your own dataset:

1. **Prepare your dataset** in YOLO format:
```
dataset/
├── train/
│   ├── images/
│   └── labels/
├── valid/
│   ├── images/
│   └── labels/
└── test/
    ├── images/
    └── labels/
```

2. **Update data.yaml** with your dataset paths and classes

3. **Run training**:
```bash
python train.py
```

4. **The trained model** will be saved as `best.pt`

## 🌐 Deployment

### Streamlit Cloud

1. **Push your code to GitHub**
```bash
git add .
git commit -m "Initial commit"
git push origin main
```

2. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub repository
   - Select the `app.py` file
   - Click "Deploy"

### Important Notes for Deployment
- Ensure `best.pt` is included in your repository (if < 100MB)
- Use `opencv-python-headless` in requirements.txt (already configured)
- Set appropriate upload limits in `.streamlit/config.toml`

### Local Deployment

For production deployment on your own server:

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

## 🛠️ Troubleshooting

### Model Not Loading
- Ensure `best.pt` exists in the project directory
- Check that the file is not corrupted
- Verify you have sufficient RAM (model requires ~50MB)

### Video Processing Issues
- For large videos, use frame skipping to reduce processing time
- Ensure sufficient disk space for output videos
- Check video codec compatibility (MP4 with H.264 recommended)

### Webcam Not Working
- Ensure camera permissions are granted
- Run the app locally (webcam may not work on cloud deployments)
- Check that no other application is using the camera

## 📝 Dataset Information

This model was trained on a custom helmet detection dataset with:
- **Training Images:** ~1500 images
- **Validation Images:** ~300 images
- **Test Images:** ~200 images
- **Annotations:** YOLO format bounding boxes

Dataset source: Custom collected and annotated data

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) for the amazing YOLO implementation
- [Streamlit](https://streamlit.io/) for the fantastic web framework
- Dataset contributors and annotators

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with ❤️ for Safety**
