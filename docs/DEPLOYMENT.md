# 🚀 Deployment Guide

This guide provides step-by-step instructions for deploying the Helmet Detection System to various platforms.

## 📋 Table of Contents
- [Streamlit Cloud Deployment](#streamlit-cloud-deployment)
- [Local Production Deployment](#local-production-deployment)
- [Docker Deployment](#docker-deployment-optional)
- [Troubleshooting](#troubleshooting)

---

## 🌐 Streamlit Cloud Deployment

Streamlit Cloud is the easiest way to deploy your application for free.

### Prerequisites
- GitHub account
- Git installed locally
- Streamlit Cloud account (free at [share.streamlit.io](https://share.streamlit.io))

### Step 1: Prepare Your Repository

1. **Initialize Git** (if not already done):
```bash
cd f:\Projects\Helmet-Detection
git init
```

2. **Add all files**:
```bash
git add .
git commit -m "Initial commit: Helmet Detection System"
```

3. **Create a GitHub repository**:
   - Go to [github.com](https://github.com)
   - Click "New Repository"
   - Name it `helmet-detection`
   - Don't initialize with README (we already have one)
   - Click "Create repository"

4. **Push to GitHub**:
```bash
git remote add origin https://github.com/YOUR_USERNAME/helmet-detection.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy on Streamlit Cloud

1. **Go to Streamlit Cloud**:
   - Visit [share.streamlit.io](https://share.streamlit.io)
   - Sign in with your GitHub account

2. **Create New App**:
   - Click "New app"
   - Select your repository: `YOUR_USERNAME/helmet-detection`
   - Branch: `main`
   - Main file path: `app.py`
   - Click "Deploy!"

3. **Wait for Deployment**:
   - Initial deployment takes 2-5 minutes
   - Watch the logs for any errors
   - Once complete, you'll get a public URL

### Step 3: Verify Deployment

1. **Test the Application**:
   - Upload a test image
   - Verify detections work correctly
   - Check all tabs function properly

2. **Monitor Resources**:
   - Streamlit Cloud free tier has limitations
   - Monitor app performance
   - Check logs for any issues

### Important Notes for Streamlit Cloud

⚠️ **File Size Limits**:
- Maximum file size: 100MB per file
- `best.pt` model file should be < 100MB (ours is ~5.5MB ✅)

⚠️ **Upload Limits**:
- Default upload limit: 200MB (configured in `.streamlit/config.toml`)
- For larger videos, users may need to compress them

⚠️ **Webcam Feature**:
- Webcam detection may not work on cloud deployments
- Works best on local deployments

---

## 💻 Local Production Deployment

For running the application on your own server or local machine in production mode.

### Prerequisites
- Python 3.8+
- Sufficient RAM (minimum 2GB recommended)
- Network access (if deploying on server)

### Step 1: Setup Environment

1. **Create virtual environment**:
```bash
python -m venv venv
```

2. **Activate virtual environment**:
   - Windows:
     ```bash
     .\venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application

1. **Basic run**:
```bash
streamlit run app.py
```

2. **Production run with custom settings**:
```bash
streamlit run app.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false
```

### Step 3: Access the Application

- **Local access**: `http://localhost:8501`
- **Network access**: `http://YOUR_IP:8501`

### Running as a Service (Linux)

Create a systemd service file `/etc/systemd/system/helmet-detection.service`:

```ini
[Unit]
Description=Helmet Detection Streamlit App
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/path/to/Helmet-Detection
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl enable helmet-detection
sudo systemctl start helmet-detection
sudo systemctl status helmet-detection
```

---

## 🐳 Docker Deployment (Optional)

For containerized deployment.

### Create Dockerfile

Create a file named `Dockerfile` in the project root:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Run the application
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Build and Run

1. **Build the Docker image**:
```bash
docker build -t helmet-detection .
```

2. **Run the container**:
```bash
docker run -p 8501:8501 helmet-detection
```

3. **Access the application**:
   - Open browser to `http://localhost:8501`

### Docker Compose (Optional)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  helmet-detection:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./best.pt:/app/best.pt
    restart: unless-stopped
    environment:
      - STREAMLIT_SERVER_HEADLESS=true
      - STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
```

Run with:
```bash
docker-compose up -d
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Model Not Loading
**Error**: `Error loading model from best.pt`

**Solutions**:
- Verify `best.pt` exists in the project directory
- Check file permissions
- Ensure sufficient RAM (model needs ~50MB)
- Try re-downloading or re-training the model

#### 2. OpenCV Import Error
**Error**: `ImportError: libGL.so.1: cannot open shared object file`

**Solution** (Linux):
```bash
apt-get update
apt-get install -y libgl1-mesa-glx libglib2.0-0
```

#### 3. Large File Upload Fails
**Error**: Upload fails for large videos

**Solutions**:
- Increase upload limit in `.streamlit/config.toml`
- Compress video before uploading
- Use frame skipping for faster processing

#### 4. Slow Video Processing
**Issue**: Video processing is very slow

**Solutions**:
- Enable frame skipping (skip every 2-3 frames)
- Use a smaller video resolution
- Process shorter video clips
- Use a machine with better CPU/GPU

#### 5. Webcam Not Working
**Issue**: Webcam detection doesn't work

**Solutions**:
- Ensure camera permissions are granted
- Run locally (webcam may not work on cloud)
- Check that no other app is using the camera
- Try a different browser

#### 6. Deployment Fails on Streamlit Cloud
**Error**: Deployment fails with dependency errors

**Solutions**:
- Check `requirements.txt` for correct versions
- Ensure `opencv-python-headless` is used (not `opencv-python`)
- Check Streamlit Cloud logs for specific errors
- Verify Python version compatibility (3.8-3.11)

### Performance Optimization

#### For Faster Inference:
1. Use frame skipping for videos
2. Reduce input image size (resize before processing)
3. Increase confidence threshold to reduce detections
4. Use GPU if available (requires CUDA setup)

#### For Lower Memory Usage:
1. Process videos in chunks
2. Clear cache periodically
3. Limit batch processing size
4. Use smaller model variant if needed

### Getting Help

If you encounter issues not covered here:

1. **Check Logs**:
   - Streamlit Cloud: View deployment logs
   - Local: Check terminal output

2. **GitHub Issues**:
   - Search existing issues
   - Create new issue with details

3. **Streamlit Community**:
   - [Streamlit Forum](https://discuss.streamlit.io/)
   - [Streamlit Documentation](https://docs.streamlit.io/)

---

## 📊 Monitoring and Maintenance

### Health Checks

Monitor your deployment:
- Check application uptime
- Monitor resource usage (CPU, RAM)
- Track error rates in logs
- Test functionality regularly

### Updates

To update your deployment:

1. **Make changes locally**
2. **Test thoroughly**
3. **Commit and push**:
```bash
git add .
git commit -m "Description of changes"
git push origin main
```
4. **Streamlit Cloud auto-deploys** on push

### Backup

Important files to backup:
- `best.pt` (trained model)
- `data.yaml` (dataset configuration)
- Custom code changes
- Configuration files

---

## 🎉 Success!

Your Helmet Detection System should now be deployed and running!

**Next Steps**:
- Share your deployment URL
- Gather user feedback
- Monitor performance
- Plan improvements

**Need Help?** Open an issue on GitHub or contact the development team.

---

**Happy Deploying! 🚀**
