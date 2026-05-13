#!/bin/bash

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║   🎥 CSMS Premium v5.0 - Crowd Stability Monitoring System  ║"
echo "║                                                              ║"
echo "║   Production-Ready Multi-Camera AI Surveillance              ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "🔍 Checking requirements..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi
echo "✅ Python 3 found"

# Check if in virtual environment (recommended)
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  Not in virtual environment (recommended but not required)"
fi

# Check requirements
echo ""
echo "📦 Checking dependencies..."
python3 -c "import streamlit" 2>/dev/null || {
    echo "❌ Streamlit not installed"
    echo "📥 Installing requirements..."
    pip install -r requirements.txt
}

python3 -c "import cv2" 2>/dev/null || {
    echo "❌ OpenCV not installed"
    echo "📥 Installing requirements..."
    pip install -r requirements.txt
}

python3 -c "from ultralytics import YOLO" 2>/dev/null || {
    echo "❌ Ultralytics not installed"
    echo "📥 Installing requirements..."
    pip install -r requirements.txt
}

echo "✅ All dependencies ready"
echo ""
echo "🚀 Launching CSMS Premium..."
echo ""
echo "📌 Dashboard will open at: http://localhost:8501"
echo ""
echo "💡 Quick Tips:"
echo "   • Upload videos or use webcam from sidebar"
echo "   • Select appropriate context mode for your event"
echo "   • System learns baseline after 2-3 minutes"
echo "   • Alerts trigger after sustained danger (5 frames)"
echo ""
echo "🛑 Press Ctrl+C to stop"
echo ""
echo "════════════════════════════════════════════════════════════════"
echo ""

# Launch Streamlit
streamlit run app_final_premium.py \
    --server.headless true \
    --server.fileWatcherType none \
    --theme.base light

echo ""
echo "👋 CSMS Premium stopped"
echo "✅ All cameras released"
