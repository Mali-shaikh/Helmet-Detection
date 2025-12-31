"""
Utility functions for Helmet Detection System
"""
import cv2
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Dict, Tuple
import tempfile
import os


def calculate_detection_stats(results) -> Dict:
    """
    Calculate statistics from YOLO detection results
    
    Args:
        results: YOLO results object
        
    Returns:
        Dictionary containing detection statistics
    """
    stats = {
        'total_detections': 0,
        'class_counts': {},
        'confidence_scores': [],
        'class_names': []
    }
    
    if len(results[0].boxes) > 0:
        boxes = results[0].boxes
        stats['total_detections'] = len(boxes)
        
        for box in boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            name = results[0].names[cls]
            
            # Count by class
            if name not in stats['class_counts']:
                stats['class_counts'][name] = 0
            stats['class_counts'][name] += 1
            
            # Store confidence scores
            stats['confidence_scores'].append(conf)
            stats['class_names'].append(name)
    
    return stats


def create_detection_chart(stats: Dict) -> go.Figure:
    """
    Create a bar chart showing detection counts by class
    
    Args:
        stats: Detection statistics dictionary
        
    Returns:
        Plotly figure object
    """
    if not stats['class_counts']:
        # Return empty figure
        fig = go.Figure()
        fig.add_annotation(
            text="No detections found",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20, color="gray")
        )
        return fig
    
    classes = list(stats['class_counts'].keys())
    counts = list(stats['class_counts'].values())
    
    # Define colors for each class
    color_map = {
        'Head': '#FF6B6B',
        'Helmet': '#4ECDC4',
        'Person': '#45B7D1'
    }
    colors = [color_map.get(cls, '#95E1D3') for cls in classes]
    
    fig = go.Figure(data=[
        go.Bar(
            x=classes,
            y=counts,
            marker_color=colors,
            text=counts,
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Detection Count by Class",
        xaxis_title="Class",
        yaxis_title="Count",
        template="plotly_dark",
        height=400,
        showlegend=False
    )
    
    return fig


def create_confidence_chart(stats: Dict) -> go.Figure:
    """
    Create a histogram showing confidence score distribution
    
    Args:
        stats: Detection statistics dictionary
        
    Returns:
        Plotly figure object
    """
    if not stats['confidence_scores']:
        fig = go.Figure()
        fig.add_annotation(
            text="No detections found",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20, color="gray")
        )
        return fig
    
    fig = go.Figure(data=[
        go.Histogram(
            x=stats['confidence_scores'],
            nbinsx=20,
            marker_color='#4ECDC4',
            name='Confidence'
        )
    ])
    
    fig.update_layout(
        title="Confidence Score Distribution",
        xaxis_title="Confidence Score",
        yaxis_title="Frequency",
        template="plotly_dark",
        height=400,
        showlegend=False
    )
    
    return fig


def export_detections_to_csv(all_stats: List[Dict], filenames: List[str]) -> str:
    """
    Export detection results to CSV file
    
    Args:
        all_stats: List of detection statistics dictionaries
        filenames: List of corresponding filenames
        
    Returns:
        Path to the created CSV file
    """
    data = []
    
    for filename, stats in zip(filenames, all_stats):
        for i, (cls_name, conf) in enumerate(zip(stats['class_names'], stats['confidence_scores'])):
            data.append({
                'filename': filename,
                'detection_id': i + 1,
                'class': cls_name,
                'confidence': conf
            })
    
    df = pd.DataFrame(data)
    
    # Save to temp file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='w')
    df.to_csv(temp_file.name, index=False)
    temp_file.close()
    
    return temp_file.name


def save_video_with_detections(video_path: str, model, conf_threshold: float = 0.25) -> Tuple[str, List[Dict]]:
    """
    Process video and save with detections
    
    Args:
        video_path: Path to input video
        model: YOLO model
        conf_threshold: Confidence threshold for detections
        
    Returns:
        Tuple of (output_video_path, frame_stats_list)
    """
    cap = cv2.VideoCapture(video_path)
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Create output video file
    output_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4').name
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    frame_stats = []
    
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break
        
        # Run detection
        results = model(frame, conf=conf_threshold)
        
        # Get stats for this frame
        stats = calculate_detection_stats(results)
        frame_stats.append(stats)
        
        # Get annotated frame
        annotated_frame = results[0].plot()
        
        # Write to output
        out.write(annotated_frame)
    
    cap.release()
    out.release()
    
    return output_path, frame_stats


def get_custom_css() -> str:
    """
    Return custom CSS for modern UI styling
    
    Returns:
        CSS string
    """
    return """
    <style>
    /* Import modern font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    /* Global styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
    }
    
    /* Headers */
    h1 {
        background: linear-gradient(120deg, #f093fb 0%, #f5576c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        font-size: 3rem !important;
        margin-bottom: 1rem;
        animation: fadeIn 1s ease-in;
    }
    
    h2, h3 {
        color: #4ECDC4;
        font-weight: 600;
    }
    
    /* Cards */
    .stTabs [data-baseweb="tab-panel"] {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        border: 1px solid rgba(255, 255, 255, 0.18);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px 0 rgba(102, 126, 234, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px 0 rgba(102, 126, 234, 0.6);
    }
    
    /* File uploader */
    .stFileUploader {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 1.5rem;
        border: 2px dashed rgba(78, 205, 196, 0.5);
        transition: all 0.3s ease;
    }
    
    .stFileUploader:hover {
        border-color: #4ECDC4;
        background: rgba(78, 205, 196, 0.1);
    }
    
    /* Sidebar */
    .css-1d391kg {
        background: linear-gradient(180deg, #2d3561 0%, #1f2544 100%);
    }
    
    /* Success/Error messages */
    .stSuccess {
        background: rgba(78, 205, 196, 0.2);
        border-left: 4px solid #4ECDC4;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stError {
        background: rgba(255, 107, 107, 0.2);
        border-left: 4px solid #FF6B6B;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Stats cards */
    .stat-card {
        background: linear-gradient(135deg, rgba(78, 205, 196, 0.2) 0%, rgba(69, 183, 209, 0.2) 100%);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(78, 205, 196, 0.3);
        backdrop-filter: blur(10px);
    }
    
    .stat-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #4ECDC4;
    }
    
    .stat-label {
        font-size: 1rem;
        color: rgba(255, 255, 255, 0.7);
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    </style>
    """


def create_stat_card(label: str, value: str) -> str:
    """
    Create HTML for a statistics card
    
    Args:
        label: Label for the statistic
        value: Value to display
        
    Returns:
        HTML string
    """
    return f"""
    <div class="stat-card">
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """
