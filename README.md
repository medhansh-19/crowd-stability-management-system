# CSMS Premium v5.0 - Complete Package

## 🎉 What's Included

This is the **complete, production-ready CSMS system** with:

- ✅ **Multi-frame CSI validation** (no false alerts)
- ✅ **Sound alerts** (browser-based audio)
- ✅ **Baseline calibration** (learns from history)
- ✅ **Premium white UI** (professional design)
- ✅ **Multi-camera support** (up to 4 cameras)
- ✅ **Historical trends** (database storage)
- ✅ **Context modes** (concert, stadium, transit, etc.)

---

## 📁 Complete File Structure

```
csms-premium/
├── app_final_premium.py      # Main application (PREMIUM UI)
├── metrics.py                 # Improved CSI calculation with validation
├── alert_system.py            # Sound alerts + sustained tracking
├── config.py                  # Improved configuration
├── detection.py               # YOLOv8 person detection
├── database.py                # SQLite database for history
├── context_modes.py           # Event-specific thresholds
├── utils.py                   # Utility functions
├── risk_engine.py             # Risk analysis
├── requirements.txt           # Python dependencies
├── launch.sh                  # Quick launch script
├── README.md                  # This file
└── yolov8n.pt                 # YOLOv8 model (auto-downloaded)
```

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies

```bash
# Install Python packages
pip install -r requirements.txt
```

### Step 2: Launch Application

```bash
# Option A: Direct launch
streamlit run app_final_premium.py

# Option B: Use launch script
chmod +x launch.sh
./launch.sh
```

### Step 3: Add Cameras

1. Open browser at http://localhost:8501
2. Click "Upload Videos" in sidebar
3. Upload your crowd videos
4. Watch real-time monitoring!

---

## 🎯 Key Features

### 1. Premium White UI

- **Clean Design**: Professional white theme
- **Smooth Animations**: Card hover effects, pulsing alerts
- **Color-Coded Risk**: Green (stable), Yellow (unstable), Red (critical)
- **Responsive Layout**: Adapts to screen size

### 2. Accurate CSI (Multi-Frame Validation)

**Before:**
- Single-frame calculation
- CSI jumps 20-30 points
- False alerts every few seconds

**After:**
- 5-frame validation buffer
- Smooth CSI trends
- Only alerts when sustained

**Example:**
```
Frame 1: CSI=72 → Buffered
Frame 2: CSI=68 → Buffered
Frame 3: CSI=75 → Buffered
Frame 4: CSI=70 → Buffered
Frame 5: CSI=74 → Average: 71.8

If sustained danger (avg signals ≥ 2.5):
  → Alert triggered with sound
Else:
  → No alert (temporary spike)
```

### 3. Sound Alerts

Three alert levels with distinct sounds:

| Level | CSI Range | Sound | Visual |
|-------|-----------|-------|--------|
| **Critical** | 85-100 | High-pitched urgent beeps | Red pulsing banner |
| **Warning** | 70-85 | Medium-pitched beeps | Orange banner |
| **Caution** | 60-70 | Low-pitched beep | Blue info banner |

**Requirements:**
- Modern browser (Chrome/Firefox/Edge)
- Enable autoplay in browser settings
- Click page once if sound doesn't play

### 4. Baseline Calibration

System learns "normal" for each camera:

```python
# After 2 minutes of monitoring:
Baseline CSI: 35.2
Baseline Density: 0.18
Baseline Movement: 72.5

# New frame analysis:
Current CSI: 45
Deviation from baseline: +28%

If deviation < 30%:
  → Within normal variation (no alert)
Else:
  → Significantly abnormal (investigate)
```

**Benefits:**
- Concert entrance with 100 people = normal
- Mall with 100 people = critical
- Same crowd, different context, different risk

### 5. Context Modes

8 pre-configured contexts with optimized thresholds:

| Context | Icon | CSI Thresholds | Characteristics |
|---------|------|----------------|-----------------|
| General | 🏢 | 30/60 | Balanced for typical crowds |
| Concert | 🎵 | 45/75 | High energy, dancing expected |
| Stadium | ⚽ | 35/65 | Periodic surges, seated crowd |
| Transit | 🚇 | 25/55 | Directional flow critical |
| Protest | 📢 | 20/50 | Sudden movements = high risk |
| Emergency | 🚨 | 15/40 | Exit flow critical |
| Shopping | 🛍️ | 30/60 | Slow movement normal |
| Religious | 🕌 | 25/55 | Entry/exit surge monitoring |

---

## 📊 Understanding CSI

### What is CSI?

**Crowd Stability Index (CSI)** is a 0-100 score representing crowd safety:

```
CSI = Weighted combination of:
  • 30% - Movement stability (are people flowing smoothly?)
  • 25% - Density score (people per unit area)
  • 25% - Bottleneck detection (congestion points)
  • 20% - Behavior change (sudden shifts in movement)
```

### CSI Ranges

| Range | Risk Level | Meaning | Action |
|-------|-----------|---------|--------|
| **0-35** | 🟢 Stable | Normal conditions | Monitor |
| **35-65** | 🟡 Unstable | Elevated risk | Increase vigilance |
| **65-100** | 🔴 Critical | Dangerous conditions | Immediate intervention |

### What Affects CSI?

**Increases CSI (worse):**
- High density (cramped conditions)
- Low movement (<30% of crowd moving)
- Severe bottlenecks (3x density imbalance)
- Erratic movement (sudden speed changes)
- Multiple danger signals sustained

**Decreases CSI (better):**
- Smooth flow (40-60% moving steadily)
- Balanced distribution across zones
- Consistent directional movement
- Lower density
- No bottlenecks

---

## 🧪 Testing Your System

### Test 1: Normal Crowd (Should Show Low CSI)

**Video:** People walking in mall or street

**Expected Results:**
- ✅ CSI: 15-40
- ✅ Risk Level: Green (Stable)
- ✅ No alerts
- ✅ Movement Stability: 60-80

**If Failed:**
```python
# Edit config.py
CSI_MEDIUM = 75  # Increase from 65
MOVEMENT_THRESHOLD = 4  # Increase from 3
```

### Test 2: Baseline Learning (Should Calibrate)

**Steps:**
1. Upload video
2. Let run for 2-3 minutes
3. Check console for "✅ Baseline calibrated"
4. Stop and restart app
5. System should load baseline from database

**Expected Results:**
- ✅ Console message: "✅ Baseline calibrated: CSI=XX.X"
- ✅ CSI more stable on restart
- ✅ Info banner shows "Baseline Active"

**If Failed:**
```bash
# Check database exists
ls -la csms_data.db

# Run longer (need 30+ data points)
# Then restart app
```

### Test 3: Sustained Alerts (Should Require 5 Frames)

**Video:** Dense crowd or bottleneck

**Expected Progression:**
```
Frame 1: "Elevated conditions (1/5 frames)"
Frame 2: "Elevated conditions (2/5 frames)"
Frame 3: "Elevated conditions (3/5 frames)"
Frame 4: "Elevated conditions (4/5 frames)"
Frame 5: 🚨 ALERT + Sound plays
```

**Expected Results:**
- ✅ Alerts only after 5 consecutive frames
- ✅ Sound plays once (not repeating)
- ✅ Banner shows "Sustained for X frames"

**If Failed:**
```python
# Edit config.py
ALERT_SUSTAINED_FRAMES = 3  # Reduce from 5
```

### Test 4: Sound System (Should Play Audio)

**Expected:**
- Critical alert: High-pitched urgent beeps
- Warning alert: Medium beeps
- Caution alert: Low beep

**If Failed:**

**Option A - Browser Settings:**
```
Chrome: chrome://flags/#autoplay-policy
Set to: "No user gesture required"
Restart browser
```

**Option B - Disable Sound:**
```python
# Edit config.py
ALERT_SOUND_ENABLED = False
```

---

## ⚙️ Configuration Guide

### Basic Settings (config.py)

```python
# Detection
CONFIDENCE_THRESHOLD = 0.5  # YOLOv8 confidence (0-1)
FRAME_SKIP = 2              # Process every Nth frame

# Movement
MOVEMENT_THRESHOLD = 3      # Min pixels to count as "moving"
STABILITY_GOOD = 0.4        # 40% moving = good flow

# Density
DENSITY_LOW = 0.15          # Low density threshold
DENSITY_MEDIUM = 0.30       # Medium density
DENSITY_HIGH = 0.55         # High density

# CSI Thresholds
CSI_LOW = 35                # Below = Stable
CSI_MEDIUM = 65             # Above = Critical

# Alerts
ALERT_SUSTAINED_FRAMES = 5  # Frames needed for alert
ALERT_COOLDOWN_SECONDS = 3  # Time between alerts
ALERT_SOUND_ENABLED = True  # Enable/disable sound

# Validation
VALIDATION_BUFFER_SIZE = 5  # Multi-frame buffer
MIN_DANGER_SIGNALS = 3      # Signals needed for alert
```

### Tuning for Your Environment

**If too many false alerts:**
```python
CSI_MEDIUM = 75                 # More tolerant
ALERT_SUSTAINED_FRAMES = 7      # Need more frames
MIN_DANGER_SIGNALS = 4          # Need more signals
MOVEMENT_THRESHOLD = 4          # Stricter movement
```

**If missing real danger:**
```python
CSI_MEDIUM = 60                 # More sensitive
ALERT_SUSTAINED_FRAMES = 3      # Fewer frames needed
MIN_DANGER_SIGNALS = 2          # Fewer signals
MOVEMENT_THRESHOLD = 2          # Looser movement
```

**For different frame rates:**
```python
# High FPS video (60 fps)
FRAME_SKIP = 4                  # Skip more frames

# Low FPS video (15 fps)
FRAME_SKIP = 1                  # Process every frame
```

---

## 📈 Using Historical Trends

### What Gets Stored

Every second, the system saves:
- CSI score
- People count
- Density
- Movement stability
- All zone densities
- Entry/exit rates
- Panic probability
- Timestamps

### Viewing Trends

1. Click **"📈 Historical Trends"** tab
2. Select time range (10 min / 1 hr / 24 hr)
3. View:
   - CSI over time chart
   - People count chart
   - Per-camera analysis
   - Zone hotspots

### Using Trends for Insights

**Example 1: Peak Times**
```
Chart shows CSI spike at 3 PM daily
→ Schedule more staff at 3 PM
```

**Example 2: Problem Zones**
```
Zone 5 consistently highest density
→ Add barriers to redistribute crowd
→ Open additional exit in Zone 5
```

**Example 3: Event Comparison**
```
Concert A: Avg CSI 45, Max 68
Concert B: Avg CSI 52, Max 89
→ Concert B needs better crowd management
```

---

## 🎓 Advanced Features

### Multi-Camera Coordination

System aggregates risk across all cameras:

```
Camera 1: CSI 45 (stable)
Camera 2: CSI 72 (critical, sustained)
Camera 3: CSI 38 (stable)

System Risk: HIGH
Reason: 1 camera sustained critical
Action: System-wide warning banner
```

### Context Switching

Change context mode for different events:

```
Morning (shopping): 🛍️ Shopping context
  → CSI threshold: 30/60
  → Slow movement expected

Evening (concert): 🎵 Concert context
  → CSI threshold: 45/75
  → High energy expected
  → Same crowd, different thresholds
```

### Database Management

**View data:**
```python
from database import get_database
db = get_database()

# Get last hour
stats = db.get_statistics(camera_id=1, hours=1)
print(stats)

# Get trends
trends = db.get_trend_analysis(camera_id=1, minutes=10)
print(trends)
```

**Cleanup old data:**
```python
# Keep last 7 days only
db.cleanup_old_data(days=7)
```

---

## 🚨 Troubleshooting

### Issue: CSI Always High (60+)

**Causes:**
- Thresholds too sensitive
- Video has very active crowd
- Baseline not calibrated

**Solutions:**
```python
# 1. Increase thresholds
CSI_MEDIUM = 75

# 2. Wait for baseline (2+ min)
# 3. Use appropriate context mode
```

### Issue: No Sound on Alerts

**Causes:**
- Browser blocking autoplay
- Sound disabled in config
- No audio device

**Solutions:**
```
1. Enable browser autoplay
2. Click page once before alerts
3. Check config.ALERT_SOUND_ENABLED
4. Try different browser
```

### Issue: Baseline Not Calibrating

**Causes:**
- Not enough data (<30 points)
- Database file permissions
- Haven't restarted app

**Solutions:**
```bash
# 1. Run for 2+ minutes
# 2. Restart app
# 3. Check database exists
ls -la csms_data.db

# 4. Check permissions
chmod 666 csms_data.db
```

### Issue: App Slow / Laggy

**Causes:**
- Too many cameras
- Low-end hardware
- High resolution video

**Solutions:**
```python
# 1. Increase frame skip
FRAME_SKIP = 4

# 2. Reduce camera count
MAX_CAMERAS = 2

# 3. Use smaller videos
# Resize before upload
```

### Issue: Alerts Too Frequent

**Causes:**
- Thresholds too strict
- Sustained frames too low
- Normal crowd variation

**Solutions:**
```python
# Increase sustained frames
ALERT_SUSTAINED_FRAMES = 7

# Increase thresholds
CSI_MEDIUM = 75
MIN_DANGER_SIGNALS = 4
```

---

## 📞 Support & Documentation

### Quick Links

- **Implementation Guide**: `IMPLEMENTATION_GUIDE_FIXES.md`
- **Quick Reference**: `QUICK_REFERENCE.md`
- **Complete Summary**: `CSMS_FIXES_SUMMARY.md`

### Console Debug Mode

Enable detailed logging:

```python
# Add to top of app_final_premium.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Performance Monitoring

Check processing speed:

```python
# Inside render_live_tab()
start = time.time()
# ... processing ...
elapsed = time.time() - start
st.sidebar.metric("Processing Time", f"{elapsed*1000:.0f}ms")
```

---

## 🎉 Success Criteria

Your system is working correctly if:

- [ ] ✅ Normal video shows CSI 15-40
- [ ] ✅ Baseline calibration message appears
- [ ] ✅ Alerts only after sustained conditions
- [ ] ✅ Sound plays on critical/warning
- [ ] ✅ No false alerts on normal crowds
- [ ] ✅ UI is responsive and smooth
- [ ] ✅ Database storing metrics
- [ ] ✅ Trends tab shows charts
- [ ] ✅ Multiple cameras work
- [ ] ✅ Context modes change thresholds

---

## 🏆 Production Deployment Checklist

Before going live:

- [ ] Tested with real crowd footage
- [ ] Thresholds tuned for environment
- [ ] Baseline calibrated (2+ hours data)
- [ ] Alert recipients defined
- [ ] Backup plan for system failure
- [ ] Database backup configured
- [ ] Performance >15 FPS
- [ ] Team trained on system
- [ ] Emergency procedures documented

---

## 📜 License & Credits

**CSMS Premium v5.0**
- Built with YOLOv8, Streamlit, OpenCV
- Premium UI design with modern aesthetics
- Production-ready crowd monitoring system

**Made with ❤️ for safer events**

---

## 🚀 You're Ready!

Your CSMS Premium system is:
- ✅ Production-ready
- ✅ Highly accurate
- ✅ Beautifully designed
- ✅ Easy to use

**Start monitoring and keep crowds safe! 🎉**
