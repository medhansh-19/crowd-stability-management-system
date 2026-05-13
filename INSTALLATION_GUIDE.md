# 🚀 CSMS PREMIUM v5.0 - INSTALLATION GUIDE

## 📦 What You're Getting

**Complete, Production-Ready Package:**

✅ All 12 essential files
✅ Premium white UI design
✅ Multi-frame CSI validation (accurate)
✅ Sound alert system (browser-based)
✅ Baseline calibration (scene learning)
✅ Historical trends database
✅ Multi-camera support
✅ 8 context modes

---

## 📁 Downloaded Files (12 Total)

### Core Application:
1. **app_final_premium.py** - Main app with premium UI
2. **requirements.txt** - Python dependencies
3. **launch.sh** - Quick launch script
4. **README.md** - Complete documentation

### Processing Modules:
5. **metrics.py** - Improved CSI calculation
6. **alert_system.py** - Sound alerts + tracking
7. **config.py** - Configuration settings
8. **detection.py** - YOLOv8 person detection

### Supporting Modules:
9. **database.py** - SQLite database
10. **context_modes.py** - Event contexts
11. **utils.py** - Utility functions
12. **risk_engine.py** - Risk analysis

### Documentation:
- **IMPLEMENTATION_GUIDE_FIXES.md** - Detailed fixes guide
- **QUICK_REFERENCE.md** - Quick reference card
- **CSMS_FIXES_SUMMARY.md** - Complete summary

---

## ⚡ SUPER QUICK START (3 Steps)

### Step 1: Extract Files (30 seconds)

```bash
# Create project folder
mkdir csms-premium
cd csms-premium

# Move all downloaded files here
# (Drag & drop from Downloads folder)
```

### Step 2: Install Dependencies (2 minutes)

```bash
# Install Python packages
pip install -r requirements.txt

# Wait for installation to complete...
```

### Step 3: Launch! (Instant)

```bash
# Option A: Use launch script (recommended)
chmod +x launch.sh
./launch.sh

# Option B: Direct launch
streamlit run app_final_premium.py
```

**That's it! Browser opens automatically** 🎉

---

## 🖥️ Detailed Installation

### Prerequisites

**Required:**
- Python 3.8 or higher
- 4GB RAM minimum
- Webcam (optional, for live monitoring)

**Operating System:**
- ✅ Windows 10/11
- ✅ macOS 10.14+
- ✅ Linux (Ubuntu 20.04+)

### Step-by-Step Installation

#### 1. Create Project Directory

**Windows:**
```cmd
mkdir C:\csms-premium
cd C:\csms-premium
```

**macOS/Linux:**
```bash
mkdir ~/csms-premium
cd ~/csms-premium
```

#### 2. Copy Downloaded Files

Move all 12 downloaded files to this folder:
- app_final_premium.py
- requirements.txt
- launch.sh
- etc.

**Verify files:**
```bash
ls -la
# Should see 12 .py, .txt, .sh, .md files
```

#### 3. Create Virtual Environment (Recommended)

**Why?** Keeps dependencies isolated and clean.

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

#### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

**This installs:**
- Streamlit (web framework)
- OpenCV (video processing)
- Ultralytics (YOLOv8 AI model)
- Plotly (charts)
- NumPy, Pandas (data processing)

**Installation time:** 2-5 minutes depending on internet speed.

#### 5. Download YOLOv8 Model (Automatic)

The YOLOv8 model will download automatically on first run.

**Or download manually:**
```bash
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

**Size:** ~6 MB

#### 6. Launch Application

```bash
# Recommended: Use launch script
chmod +x launch.sh
./launch.sh

# Alternative: Direct launch
streamlit run app_final_premium.py
```

**Browser opens automatically at:**
```
http://localhost:8501
```

---

## 🎬 First Run Tutorial

### 1. Upload Your First Video

**In browser sidebar:**
1. Click **"Upload Videos"**
2. Select a crowd video (MP4, AVI, MOV)
3. Click **Open**

**✅ Camera added!** You'll see:
- Live video feed
- Real-time metrics
- CSI gauge
- Risk level (Green/Yellow/Red)

### 2. Select Context Mode

**In sidebar:**
1. Find **"🎯 Event Context"**
2. Select appropriate type:
   - Shopping mall → 🛍️ Shopping Mall
   - Concert → 🎵 Concert / Festival
   - Stadium → ⚽ Stadium / Sports
   - etc.

**Context determines:**
- CSI thresholds
- What's considered "normal"
- Alert sensitivity

### 3. Watch the System Learn

**After 2-3 minutes:**
- Console shows: "✅ Baseline calibrated: CSI=XX.X"
- System learned what's normal for this camera
- Future alerts more accurate

### 4. Test Alerts (Optional)

**To see alerts in action:**
1. Find a video with dense crowd or bottleneck
2. Upload it
3. Watch for:
   - "Elevated conditions (X/5 frames)"
   - After 5 frames: Alert banner + sound

### 5. View Historical Trends

**Click "📈 Historical Trends" tab:**
- See CSI over time chart
- People count trends
- Per-camera analysis
- Zone hotspots

---

## ⚙️ Configuration

### Quick Tweaks (config.py)

**If CSI too high on normal crowds:**
```python
# Line 25-26
CSI_LOW = 40      # Increase from 35
CSI_MEDIUM = 75   # Increase from 65
```

**If missing real danger:**
```python
# Line 25-26
CSI_LOW = 30      # Decrease from 35
CSI_MEDIUM = 60   # Decrease from 65
```

**If alerts too frequent:**
```python
# Line 34
ALERT_SUSTAINED_FRAMES = 7  # Increase from 5
```

**To disable sound:**
```python
# Line 35
ALERT_SOUND_ENABLED = False  # Change from True
```

### Performance Tuning

**For faster processing:**
```python
# Line 14
FRAME_SKIP = 4  # Increase from 2 (process every 4th frame)
```

**For better accuracy:**
```python
# Line 14
FRAME_SKIP = 1  # Process every frame (slower)
```

---

## 🧪 Testing Your Installation

### Test 1: Basic Functionality

```bash
# 1. Launch app
./launch.sh

# 2. Upload a video
# 3. Check:
✅ Video plays
✅ Metrics update
✅ Gauge shows CSI
✅ No errors in console
```

### Test 2: Baseline Calibration

```bash
# 1. Upload video
# 2. Wait 2-3 minutes
# 3. Check console for:
"✅ Baseline calibrated: CSI=XX.X"

# 4. Restart app
# 5. Upload same video
# 6. Should load baseline automatically
```

### Test 3: Alerts

```bash
# 1. Upload dense crowd video
# 2. Watch for progression:
"Elevated (1/5)"
"Elevated (2/5)"
...
"Elevated (5/5)"
🚨 ALERT + Sound

# 3. Verify:
✅ Alert after 5 frames
✅ Sound plays
✅ Banner shows "Sustained"
```

---

## 🚨 Troubleshooting Common Issues

### Issue: "ModuleNotFoundError: No module named 'streamlit'"

**Cause:** Dependencies not installed

**Fix:**
```bash
pip install -r requirements.txt
```

### Issue: "Cannot import name 'YOLO' from 'ultralytics'"

**Cause:** Ultralytics not installed correctly

**Fix:**
```bash
pip uninstall ultralytics
pip install ultralytics==8.1.0
```

### Issue: "error: Unable to open video file"

**Cause:** Video codec not supported

**Fix:**
```bash
# Install video codecs
# Windows: Install K-Lite Codec Pack
# macOS: Install via Homebrew
brew install ffmpeg

# Linux:
sudo apt-get install ffmpeg
```

### Issue: Browser doesn't open automatically

**Fix:**
```
Manually open browser and go to:
http://localhost:8501
```

### Issue: "Port 8501 already in use"

**Cause:** Another Streamlit app running

**Fix:**
```bash
# Kill existing Streamlit
pkill -f streamlit

# Or use different port
streamlit run app_final_premium.py --server.port 8502
```

### Issue: CSI always shows 60+

**Cause:** Thresholds too sensitive for your video

**Fix:**
```python
# Edit config.py
CSI_MEDIUM = 75
MOVEMENT_THRESHOLD = 4
```

### Issue: No sound on alerts

**Cause:** Browser blocking autoplay

**Fix:**
```
1. Enable autoplay in browser:
   Chrome: chrome://flags/#autoplay-policy
   Set to "No user gesture required"

2. Or click page once before alerts
```

---

## 📊 Understanding the Dashboard

### Live Feed Tab

**Camera Card (White Container):**
- **Border Color:**
  - 🟢 Green = Stable
  - 🟡 Yellow = Unstable
  - 🔴 Red = Critical

**Metrics Row:**
- 👥 People = Total detected
- 📊 Density = People per area (0-1)
- ➡️ Entry = People/sec entering
- ⬅️ Exit = People/sec exiting

**CSI Gauge:**
- **Needle Position** = Current CSI
- **Color Zones:**
  - Green zone = Stable
  - Yellow zone = Unstable
  - Red zone = Critical

**Info Boxes:**
- **Blue** = Baseline info
- **Orange** = Warning
- **Red** = Critical alert

**Recommendations:**
- AI-generated suggestions
- Context-specific advice
- Expandable panel

### Historical Trends Tab

**Statistical Summary:**
- 4 key metrics from selected time range
- Average and peak values

**CSI Trend Chart:**
- Line graph showing CSI over time
- One line per camera
- Threshold lines (green/red)

**People Count Chart:**
- Filled area chart
- Shows crowd size changes

**Per-Camera Analysis:**
- Trend direction (rising/falling/stable)
- Change amount (+/- points)
- Zone hotspots (high density areas)

---

## 🎓 Best Practices

### 1. Camera Placement

**DO:**
- ✅ Mount camera at 10-15 feet height
- ✅ Point downward at 30-45° angle
- ✅ Cover entry/exit points
- ✅ Ensure good lighting

**DON'T:**
- ❌ Point camera horizontally
- ❌ Cover too wide an area
- ❌ Use cameras in very dark areas
- ❌ Expect accuracy in extreme weather

### 2. Context Selection

**Match context to event:**
- Concert → Use "Concert / Festival"
- Sports game → Use "Stadium / Sports"
- Evacuation → Use "Emergency Evacuation"

**Don't use:**
- "General" for specialized events
- "Concert" for shopping malls
- "Emergency" for normal monitoring

### 3. Baseline Management

**Let system learn:**
- Run for 2+ hours on first day
- Don't change camera angle after calibration
- Restart after changing context mode

**Reset baseline if:**
- Camera position changed
- Event type changed significantly
- Too many false alerts

### 4. Alert Response

**When you see sustained alert:**
1. ✅ Check camera feed visually
2. ✅ Verify metrics (density, movement)
3. ✅ Read AI recommendations
4. ✅ Take appropriate action
5. ✅ Document incident

**Don't:**
- ❌ Ignore sustained alerts
- ❌ Disable alerts without investigation
- ❌ Change settings during an event

---

## 🔐 Security & Privacy

### Data Storage

**What's stored:**
- Metrics (CSI, density, etc.)
- Timestamps
- Camera IDs and names
- Zone densities

**NOT stored:**
- Video footage
- Person images
- Personal identifiable information

**Database location:**
```
csms_data.db (in project folder)
```

**To delete all data:**
```bash
rm csms_data.db
# Database recreates on next run
```

### Network Security

**App runs locally:**
- No internet required (except model download)
- No data sent to external servers
- Accessible only on your network

**To secure:**
```bash
# Restrict to localhost only
streamlit run app_final_premium.py --server.address localhost

# Or use firewall to block port 8501
```

---

## 📈 Advanced Usage

### Multi-Camera Setup

**Add multiple cameras:**
1. Upload multiple videos
2. Or mix videos + webcam
3. Each gets separate CSI tracking
4. System-wide alerts if any critical

**Recommended:**
- Max 4 cameras per machine
- Reduce FRAME_SKIP if slow

### Export Data

**From database:**
```python
from database import get_database
import pandas as pd

db = get_database()
df = db.get_metrics_by_timerange(hours=24)
df.to_csv('csms_export.csv', index=False)
```

### API Integration (Future)

Currently the app is standalone. For API integration:

1. Extract metrics from database
2. Use REST API or webhook
3. Send alerts to external system

---

## 🆘 Getting Help

### Documentation Files

1. **README.md** (this file) - Installation & usage
2. **IMPLEMENTATION_GUIDE_FIXES.md** - Detailed fixes
3. **QUICK_REFERENCE.md** - Quick tips
4. **CSMS_FIXES_SUMMARY.md** - Technical summary

### Debug Mode

Enable detailed logging:

```python
# Add to top of app_final_premium.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Console Output

Check terminal for:
- ✅ "Baseline calibrated" messages
- ⚠️ Warning messages
- ❌ Error stack traces

---

## ✅ Success Checklist

Your installation is successful if:

- [ ] App launches without errors
- [ ] Video uploads and plays
- [ ] Metrics update in real-time
- [ ] CSI gauge animates
- [ ] Context mode changes thresholds
- [ ] Baseline calibration message appears (after 2 min)
- [ ] Alerts trigger after sustained danger
- [ ] Sound plays on alerts
- [ ] Historical trends tab shows charts
- [ ] Multiple cameras work simultaneously

---

## 🎉 You're All Set!

**Your CSMS Premium v5.0 is now:**
- ✅ Installed
- ✅ Configured
- ✅ Ready for use

**Start Monitoring:**
```bash
./launch.sh
```

**Keep crowds safe with AI-powered monitoring! 🚀**

---

## 📝 Quick Command Reference

```bash
# Install dependencies
pip install -r requirements.txt

# Launch app (recommended)
./launch.sh

# Launch app (alternative)
streamlit run app_final_premium.py

# Kill running instance
pkill -f streamlit

# Check if running
ps aux | grep streamlit

# View database size
ls -lh csms_data.db

# Delete database
rm csms_data.db
```

---

**Made with ❤️ for safer events**

**CSMS Premium v5.0 - Professional Crowd Monitoring**
