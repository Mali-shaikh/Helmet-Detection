import streamlit as st
from ultralytics import YOLO
import cv2
import tempfile
from PIL import Image
import numpy as np
import plotly.graph_objects as go
from utils import (
    calculate_detection_stats,
    create_detection_chart,
    create_confidence_chart,
    export_detections_to_csv,
    save_video_with_detections,
    get_custom_css,
    create_stat_card
)
import time
import os

# Page configuration
st.set_page_config(
    page_title="Helmet Detection System",
    page_icon="🪖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS
st.markdown(get_custom_css(), unsafe_allow_html=True)

# Title with animation
st.markdown("""
    <h1 style='text-align: center; animation: fadeIn 1s ease-in;'>
        🪖 Helmet Detection System
    </h1>
    <p style='text-align: center; font-size: 1.2rem; color: rgba(255,255,255,0.8); margin-bottom: 2rem;'>
        Advanced AI-powered detection for <strong>Head</strong>, <strong>Helmet</strong>, and <strong>Person</strong>
    </p>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.header("⚙️ Model Settings")
conf_threshold = st.sidebar.slider(
    "Confidence Threshold", 
    0.0, 1.0, 0.25, 0.01,
    help="Minimum confidence score for detections"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Model Information")

# Load Model
@st.cache_resource
def load_model():
    model_path = "best.pt"
    try:
        model = YOLO(model_path)
        return model
    except Exception as e:
        st.error(f"Error loading model from {model_path}: {e}")
        return None

model = load_model()

if model:
    st.sidebar.success("✅ Model Loaded Successfully!")
    
    # Display model info
    st.sidebar.markdown(f"""
    **Classes:** {len(model.names)}
    - {', '.join(model.names.values())}
    
    **Model:** YOLOv11n
    """)
else:
    st.error("❌ Failed to load model. Please check if 'best.pt' exists.")
    st.stop()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🖼️ Image Detection", 
    "🎥 Video Detection", 
    "📦 Batch Processing",
    "📷 Webcam Detection"
])

# ==================== IMAGE DETECTION TAB ====================
with tab1:
    st.header("🖼️ Single Image Detection")
    st.markdown("Upload an image to detect helmets, heads, and persons.")
    
    uploaded_file = st.file_uploader(
        "Choose an image...", 
        type=['jpg', 'jpeg', 'png'],
        key="single_image"
    )

    if uploaded_file is not None:
        col1, col2 = st.columns(2)
        
        with col1:
            image = Image.open(uploaded_file)
            st.image(image, caption='📥 Original Image', use_container_width=True)

        if st.button("🔍 Detect Objects", key="img_detect", use_container_width=True):
            with st.spinner("🔄 Processing..."):
                start_time = time.time()
                results = model.predict(image, conf=conf_threshold)
                inference_time = time.time() - start_time
                
                # Plot results
                res_plotted = results[0].plot() 
                res_plotted_rgb = cv2.cvtColor(res_plotted, cv2.COLOR_BGR2RGB)
                
                with col2:
                    st.image(res_plotted_rgb, caption='✅ Detected Image', use_container_width=True)
                
                # Calculate statistics
                stats = calculate_detection_stats(results)
                
                # Display statistics
                st.markdown("---")
                st.subheader("📊 Detection Statistics")
                
                # Stat cards
                stat_cols = st.columns(4)
                with stat_cols[0]:
                    st.markdown(
                        create_stat_card("Total Detections", str(stats['total_detections'])),
                        unsafe_allow_html=True
                    )
                with stat_cols[1]:
                    st.markdown(
                        create_stat_card("Inference Time", f"{inference_time:.2f}s"),
                        unsafe_allow_html=True
                    )
                with stat_cols[2]:
                    helmet_count = stats['class_counts'].get('Helmet', 0)
                    st.markdown(
                        create_stat_card("Helmets", str(helmet_count)),
                        unsafe_allow_html=True
                    )
                with stat_cols[3]:
                    head_count = stats['class_counts'].get('Head', 0)
                    st.markdown(
                        create_stat_card("Heads (No Helmet)", str(head_count)),
                        unsafe_allow_html=True
                    )
                
                # Charts
                if stats['total_detections'] > 0:
                    chart_col1, chart_col2 = st.columns(2)
                    
                    with chart_col1:
                        fig = create_detection_chart(stats)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with chart_col2:
                        fig = create_confidence_chart(stats)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Detailed results
                    with st.expander("📋 Detailed Detection Results"):
                        for i, (cls_name, conf) in enumerate(zip(stats['class_names'], stats['confidence_scores'])):
                            st.write(f"**Detection {i+1}:** {cls_name} - Confidence: {conf:.2%}")
                else:
                    st.info("ℹ️ No objects detected. Try lowering the confidence threshold.")

# ==================== VIDEO DETECTION TAB ====================
with tab2:
    st.header("🎥 Video Detection")
    st.markdown("Upload a video to detect helmets, heads, and persons in real-time.")
    
    uploaded_video = st.file_uploader(
        "Choose a video...", 
        type=['mp4', 'avi', 'mov', 'mkv'],
        key="video_upload"
    )

    if uploaded_video is not None:
        # Save uploaded video to temp file
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') 
        tfile.write(uploaded_video.read())
        tfile.close()
        video_path = tfile.name

        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.video(uploaded_video)
        
        with col2:
            st.markdown("### ⚙️ Processing Options")
            frame_skip = st.slider("Frame Skip (for faster processing)", 0, 5, 0)
            save_output = st.checkbox("💾 Save processed video", value=True)

        if st.button("🎬 Process Video", key="vid_detect", use_container_width=True):
            st_frame = st.empty()
            cap = cv2.VideoCapture(video_path)
            
            progress_bar = st.progress(0)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            frame_count = 0
            processed_count = 0
            
            # For saving video
            output_writer = None
            output_path = None
            
            if save_output:
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                output_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4').name
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                output_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            # Statistics tracking
            all_frame_stats = []
            start_time = time.time()
            
            status_placeholder = st.empty()

            with st.spinner("🔄 Processing video frame by frame..."):
                while cap.isOpened():
                    success, frame = cap.read()
                    if not success:
                        break
                    
                    frame_count += 1
                    
                    # Skip frames if requested
                    if frame_skip > 0 and frame_count % (frame_skip + 1) != 0:
                        if save_output and output_writer:
                            output_writer.write(frame)
                        continue
                    
                    processed_count += 1
                    
                    # Run YOLO inference
                    results = model(frame, conf=conf_threshold, verbose=False)
                    
                    # Get stats
                    stats = calculate_detection_stats(results)
                    all_frame_stats.append(stats)

                    # Visualize
                    annotated_frame = results[0].plot()
                    annotated_frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                    
                    # Save if requested
                    if save_output and output_writer:
                        output_writer.write(annotated_frame)

                    # Display every 5th frame to avoid overwhelming
                    if frame_count % 5 == 0:
                        st_frame.image(
                            annotated_frame_rgb, 
                            caption=f"Processing Frame {frame_count}/{total_frames}",
                            channels="RGB",
                            use_container_width=True
                        )
                    
                    # Update progress
                    if total_frames > 0:
                        progress = min(frame_count / total_frames, 1.0)
                        progress_bar.progress(progress)
                        
                        # Calculate ETA
                        elapsed = time.time() - start_time
                        if frame_count > 0:
                            eta = (elapsed / frame_count) * (total_frames - frame_count)
                            status_placeholder.info(f"⏱️ Processing: {frame_count}/{total_frames} frames | ETA: {eta:.1f}s")
            
            cap.release()
            if output_writer:
                output_writer.release()
            
            processing_time = time.time() - start_time
            
            st.success(f"✅ Video processing complete! Processed {processed_count} frames in {processing_time:.2f}s")
            
            # Display video statistics
            st.markdown("---")
            st.subheader("📊 Video Statistics")
            
            # Overall stats
            total_detections = sum(s['total_detections'] for s in all_frame_stats)
            avg_detections = total_detections / len(all_frame_stats) if all_frame_stats else 0
            
            stat_cols = st.columns(4)
            with stat_cols[0]:
                st.markdown(
                    create_stat_card("Total Frames", str(total_frames)),
                    unsafe_allow_html=True
                )
            with stat_cols[1]:
                st.markdown(
                    create_stat_card("Processed Frames", str(processed_count)),
                    unsafe_allow_html=True
                )
            with stat_cols[2]:
                st.markdown(
                    create_stat_card("Total Detections", str(total_detections)),
                    unsafe_allow_html=True
                )
            with stat_cols[3]:
                st.markdown(
                    create_stat_card("Avg FPS", f"{processed_count/processing_time:.1f}"),
                    unsafe_allow_html=True
                )
            
            # Download processed video
            if save_output and output_path and os.path.exists(output_path):
                st.markdown("---")
                st.subheader("💾 Download Processed Video")
                
                with open(output_path, 'rb') as f:
                    video_bytes = f.read()
                    st.download_button(
                        label="⬇️ Download Processed Video",
                        data=video_bytes,
                        file_name="helmet_detection_output.mp4",
                        mime="video/mp4",
                        use_container_width=True
                    )

# ==================== BATCH PROCESSING TAB ====================
with tab3:
    st.header("📦 Batch Image Processing")
    st.markdown("Upload multiple images to process them all at once.")
    
    uploaded_files = st.file_uploader(
        "Choose images...", 
        type=['jpg', 'jpeg', 'png'],
        accept_multiple_files=True,
        key="batch_images"
    )

    if uploaded_files:
        st.info(f"📁 {len(uploaded_files)} images uploaded")
        
        if st.button("🚀 Process All Images", key="batch_detect", use_container_width=True):
            progress_bar = st.progress(0)
            all_results = []
            all_stats = []
            filenames = []
            
            for idx, uploaded_file in enumerate(uploaded_files):
                with st.spinner(f"Processing {uploaded_file.name}..."):
                    image = Image.open(uploaded_file)
                    results = model.predict(image, conf=conf_threshold, verbose=False)
                    
                    # Calculate stats
                    stats = calculate_detection_stats(results)
                    all_stats.append(stats)
                    filenames.append(uploaded_file.name)
                    
                    # Store results
                    res_plotted = results[0].plot()
                    res_plotted_rgb = cv2.cvtColor(res_plotted, cv2.COLOR_BGR2RGB)
                    all_results.append((uploaded_file.name, image, res_plotted_rgb, stats))
                    
                    # Update progress
                    progress_bar.progress((idx + 1) / len(uploaded_files))
            
            st.success(f"✅ Processed {len(uploaded_files)} images successfully!")
            
            # Display results in grid
            st.markdown("---")
            st.subheader("📸 Results Gallery")
            
            # Overall statistics
            total_detections = sum(s['total_detections'] for s in all_stats)
            
            stat_cols = st.columns(3)
            with stat_cols[0]:
                st.markdown(
                    create_stat_card("Total Images", str(len(uploaded_files))),
                    unsafe_allow_html=True
                )
            with stat_cols[1]:
                st.markdown(
                    create_stat_card("Total Detections", str(total_detections)),
                    unsafe_allow_html=True
                )
            with stat_cols[2]:
                avg_per_image = total_detections / len(uploaded_files) if uploaded_files else 0
                st.markdown(
                    create_stat_card("Avg per Image", f"{avg_per_image:.1f}"),
                    unsafe_allow_html=True
                )
            
            # Display images in grid (2 columns)
            for i in range(0, len(all_results), 2):
                cols = st.columns(2)
                
                for j, col in enumerate(cols):
                    if i + j < len(all_results):
                        filename, orig_img, result_img, stats = all_results[i + j]
                        
                        with col:
                            st.markdown(f"**{filename}**")
                            
                            # Show before/after
                            img_cols = st.columns(2)
                            with img_cols[0]:
                                st.image(orig_img, caption="Original", use_container_width=True)
                            with img_cols[1]:
                                st.image(result_img, caption="Detected", use_container_width=True)
                            
                            # Show stats
                            st.caption(f"🎯 Detections: {stats['total_detections']}")
                            if stats['class_counts']:
                                st.caption(f"📊 {', '.join([f'{k}: {v}' for k, v in stats['class_counts'].items()])}")
                            
                            st.markdown("---")
            
            # Export to CSV
            st.markdown("---")
            st.subheader("📥 Export Results")
            
            csv_path = export_detections_to_csv(all_stats, filenames)
            
            with open(csv_path, 'r') as f:
                csv_data = f.read()
                st.download_button(
                    label="📊 Download Results as CSV",
                    data=csv_data,
                    file_name="batch_detection_results.csv",
                    mime="text/csv",
                    use_container_width=True
                )

# ==================== WEBCAM DETECTION TAB ====================
with tab4:
    st.header("📷 Real-time Webcam Detection")
    st.markdown("Use your webcam for live helmet detection.")
    
    st.info("🚧 **Note:** Webcam detection requires running Streamlit locally with camera permissions.")
    
    # Webcam input
    enable_webcam = st.checkbox("Enable Webcam", value=False)
    
    if enable_webcam:
        st.warning("⚠️ This feature requires camera access. Please allow camera permissions when prompted.")
        
        # Use streamlit-webrtc or similar for real webcam
        # For now, we'll use the camera_input widget
        camera_image = st.camera_input("Take a picture")
        
        if camera_image is not None:
            # Process the captured image
            image = Image.open(camera_image)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.image(image, caption="📸 Captured Image", use_container_width=True)
            
            with st.spinner("🔄 Detecting..."):
                results = model.predict(image, conf=conf_threshold)
                
                res_plotted = results[0].plot()
                res_plotted_rgb = cv2.cvtColor(res_plotted, cv2.COLOR_BGR2RGB)
                
                with col2:
                    st.image(res_plotted_rgb, caption="✅ Detection Result", use_container_width=True)
                
                # Stats
                stats = calculate_detection_stats(results)
                
                st.markdown("---")
                st.subheader("📊 Detection Results")
                
                stat_cols = st.columns(3)
                with stat_cols[0]:
                    st.markdown(
                        create_stat_card("Detections", str(stats['total_detections'])),
                        unsafe_allow_html=True
                    )
                with stat_cols[1]:
                    helmet_count = stats['class_counts'].get('Helmet', 0)
                    st.markdown(
                        create_stat_card("Helmets", str(helmet_count)),
                        unsafe_allow_html=True
                    )
                with stat_cols[2]:
                    head_count = stats['class_counts'].get('Head', 0)
                    st.markdown(
                        create_stat_card("Heads", str(head_count)),
                        unsafe_allow_html=True
                    )
    else:
        st.markdown("""
        ### 📝 Instructions:
        1. Check the "Enable Webcam" box above
        2. Allow camera permissions when prompted
        3. Click the camera button to capture an image
        4. View real-time detection results
        
        **Tip:** For continuous real-time detection, consider running the model in a loop with OpenCV.
        """)

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: rgba(255,255,255,0.6); padding: 2rem;'>
        <p>🪖 Helmet Detection System | Powered by YOLOv11 & Streamlit</p>
        <p>Built with ❤️ for Safety</p>
    </div>
""", unsafe_allow_html=True)
