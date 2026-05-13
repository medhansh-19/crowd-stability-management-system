"""
CSMS v5.0 PREMIUM - FIXED UI
Production-Ready Multi-Camera System with Proper Contrast
"""

import streamlit as st
import cv2
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import time
from datetime import datetime
import tempfile

# Import custom modules
from detection import PersonDetector
from metrics import MetricsEngine
from risk_engine import RiskEngine
from database import get_database
from context_modes import CONTEXT_MODES, get_adjusted_risk_level, get_context_advice, compare_to_expected
from alert_system import get_alert_system
import config
from utils import get_zone_boundaries, draw_zones, highlight_risk_zone

# Page config
st.set_page_config(
    page_title="CSMS Premium v5.0",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# FIXED Premium UI CSS with Proper Contrast
st.markdown("""
<style>
    /* Main background - Clean white */
    .stApp {
        background: #ffffff;
    }
    
    /* Sidebar styling - Light gray with dark text */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
        border-right: 2px solid #dee2e6;
    }
    
    [data-testid="stSidebar"] * {
        color: #1a1a1a !important;
    }
    
    /* Headers - Dark text for visibility */
    h1, h2, h3, h4, h5, h6 {
        color: #1a1a1a !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }
    
    /* All text elements - ensure dark color */
    p, span, div, label {
        color: #1a1a1a !important;
    }
    
    /* Camera containers with premium shadows */
    .camera-stable {
        background: white;
        border: 4px solid #10b981;
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0 10px 40px rgba(16, 185, 129, 0.2);
        margin-bottom: 25px;
        transition: all 0.3s ease;
    }
    
    .camera-stable:hover {
        box-shadow: 0 15px 50px rgba(16, 185, 129, 0.3);
        transform: translateY(-3px);
    }
    
    .camera-unstable {
        background: white;
        border: 4px solid #f59e0b;
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0 10px 40px rgba(245, 158, 11, 0.2);
        margin-bottom: 25px;
        transition: all 0.3s ease;
    }
    
    .camera-unstable:hover {
        box-shadow: 0 15px 50px rgba(245, 158, 11, 0.3);
        transform: translateY(-3px);
    }
    
    .camera-critical {
        background: white;
        border: 4px solid #ef4444;
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0 10px 40px rgba(239, 68, 68, 0.25);
        margin-bottom: 25px;
        animation: pulse-critical 2s infinite;
    }
    
    @keyframes pulse-critical {
        0%, 100% { 
            box-shadow: 0 10px 40px rgba(239, 68, 68, 0.25);
            transform: scale(1);
        }
        50% { 
            box-shadow: 0 15px 60px rgba(239, 68, 68, 0.5);
            transform: scale(1.02);
        }
    }
    
    /* Metrics cards */
    .metric-card {
        background: #f8f9fa;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        border: 2px solid #e9ecef;
        margin: 10px 0;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
        transform: translateY(-2px);
        border-color: #3b82f6;
    }
    
    /* Alert banners - FIXED with dark text */
    .alert-critical {
        background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
        border-left: 8px solid #dc2626;
        border-radius: 15px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 8px 30px rgba(220, 38, 38, 0.3);
        animation: slide-in 0.5s ease;
    }
    
    .alert-critical h2, .alert-critical h3, .alert-critical p {
        color: #7f1d1d !important;
    }
    
    .alert-warning {
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border-left: 8px solid #d97706;
        border-radius: 15px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 8px 30px rgba(217, 119, 6, 0.3);
        animation: slide-in 0.5s ease;
    }
    
    .alert-warning h2, .alert-warning h3, .alert-warning p {
        color: #78350f !important;
    }
    
    .alert-info {
        background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
        border-left: 8px solid #2563eb;
        border-radius: 15px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 8px 30px rgba(37, 99, 235, 0.3);
        animation: slide-in 0.5s ease;
    }
    
    .alert-info h2, .alert-info h3, .alert-info p, .alert-info small {
        color: #1e3a8a !important;
    }
    
    @keyframes slide-in {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Buttons - Bright blue with white text */
    .stButton>button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 28px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.5) !important;
        transform: translateY(-2px) !important;
    }
    
    /* Expander - light background with dark text */
    .streamlit-expanderHeader {
        background: #f8f9fa !important;
        border-radius: 12px !important;
        border: 2px solid #e9ecef !important;
        font-weight: 600 !important;
        color: #1a1a1a !important;
        padding: 15px !important;
    }
    
    /* Metrics - dark text */
    [data-testid="stMetricValue"] {
        color: #1a1a1a !important;
        font-size: 32px !important;
        font-weight: 700 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #4b5563 !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        font-size: 13px !important;
        letter-spacing: 0.5px !important;
    }
    
    /* Tabs - bright and visible */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: #f8f9fa;
        border-radius: 12px;
        padding: 8px;
        border: 2px solid #e9ecef;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        color: #4b5563 !important;
        font-weight: 600 !important;
        padding: 12px 24px !important;
        font-size: 15px !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
        color: white !important;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 15px !important;
        border: 2px solid #e9ecef !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1) !important;
    }
    
    /* Header banner - Blue with WHITE text */
    .header-banner {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        color: white !important;
        padding: 35px;
        border-radius: 20px;
        margin-bottom: 30px;
        box-shadow: 0 10px 40px rgba(59, 130, 246, 0.4);
    }
    
    .header-banner h1, .header-banner h2, .header-banner p {
        color: white !important;
    }
    
    /* Stats card */
    .stats-card {
        background: white;
        border-radius: 15px;
        padding: 25px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        border-top: 5px solid #3b82f6;
        border: 2px solid #e9ecef;
        transition: all 0.3s ease;
    }
    
    .stats-card:hover {
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
        transform: translateY(-3px);
        border-top-color: #2563eb;
    }
    
    /* File uploader - dark text */
    [data-testid="stFileUploader"] label {
        color: #1a1a1a !important;
        font-weight: 600 !important;
    }
    
    /* Selectbox - dark text */
    .stSelectbox label {
        color: #1a1a1a !important;
        font-weight: 600 !important;
    }
    
    /* Checkbox - dark text */
    .stCheckbox label {
        color: #1a1a1a !important;
        font-weight: 500 !important;
    }
    
    /* Success/Error/Warning messages */
    .stSuccess, .stError, .stWarning, .stInfo {
        border-radius: 12px !important;
        padding: 15px 20px !important;
        font-weight: 500 !important;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 12px;
        height: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f3f5;
        border-radius: 6px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        border-radius: 6px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
    }
    
    /* Sidebar branding box */
    .sidebar-brand {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        color: white !important;
        padding: 25px;
        border-radius: 15px;
        margin-bottom: 20px;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.4);
        text-align: center;
    }
    
    .sidebar-brand h1, .sidebar-brand p {
        color: white !important;
        margin: 0 !important;
    }
    /* =========================
    INPUTS / SELECTBOXES
    ========================= */

    .stSelectbox > div > div {
        background: rgba(20, 20, 35, 0.92) !important;
        color: white !important;
        border-radius: 14px !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
    }

    .stSelectbox label {
        color: #1e293b !important;
        font-weight: 600 !important;
    }

    /* Dropdown selected text */
    .stSelectbox div[data-baseweb="select"] > div {
        color: white !important;
    }

    /* Dropdown menu */
    div[role="listbox"] {
        background: #111827 !important;
        color: white !important;
    }

    /* =========================
    FILE UPLOADER
    ========================= */

    [data-testid="stFileUploader"] {
        background: linear-gradient(
            135deg,
            rgba(17,24,39,0.95),
            rgba(30,41,59,0.95)
        ) !important;

        border-radius: 22px !important;
        padding: 20px !important;
        border: 2px dashed rgba(255,255,255,0.12) !important;
    }

    /* Upload text */
    [data-testid="stFileUploader"] * {
        color: rgba(255,255,255,0.92) !important;
    }

    /* Browse button */
    [data-testid="stFileUploader"] button {
        background: linear-gradient(
            135deg,
            #2563eb,
            #3b82f6
        ) !important;

        color: white !important;
        border-radius: 12px !important;
        border: none !important;
        font-weight: 600 !important;
    }

    /* =========================
    METRIC CARDS
    ========================= */

    [data-testid="metric-container"] {
        background: white !important;
        border-radius: 18px !important;
        padding: 16px !important;
        box-shadow: 0 4px 18px rgba(0,0,0,0.08) !important;
    }

    /* =========================
    EXPANDERS
    ========================= */

    .streamlit-expanderHeader {
        font-size: 1rem !important;
        font-weight: 700 !important;
        color: #111827 !important;
    }

    /* =========================
    GENERAL TEXT
    ========================= */

    html, body, [class*="css"] {
        color: #111827;
    }

    /* =========================
    SIDEBAR
    ========================= */

    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #f8fafc,
            #eef2ff
        ) !important;
    }
    /* =========================================
    PREMIUM SELECTBOX / DROPDOWN FIX
    ========================================= */

    /* Main select container */
    div[data-baseweb="select"] > div {
        background: linear-gradient(
            135deg,
            #111827,
            #1e293b
        ) !important;

        border-radius: 14px !important;
        border: 1px solid rgba(255,255,255,0.08) !important;

        min-height: 48px !important;
    }

    /* Selected text */
    div[data-baseweb="select"] * {
        color: white !important;
        fill: white !important;
    }

    /* Dropdown popup */
    div[data-baseweb="popover"] {
        background: #111827 !important;
        border-radius: 14px !important;
        overflow: hidden !important;
    }

    /* Dropdown list */
    ul {
        background: #111827 !important;
    }

    /* Every dropdown option */
    li[role="option"] {
        background: #111827 !important;
        color: white !important;

        font-weight: 500 !important;
        padding-top: 12px !important;
        padding-bottom: 12px !important;
    }

    /* Hover */
    li[role="option"]:hover {
        background: #2563eb !important;
        color: white !important;
    }

    /* Selected option */
    li[aria-selected="true"] {
        background: rgba(59,130,246,0.25) !important;
        color: white !important;
    }

    /* Labels */
    label {
        color: #111827 !important;
        font-weight: 600 !important;
    }
    /* =========================================
    FORCE DROPDOWN OPTION TEXT WHITE
    ========================================= */

    /* Actual text inside dropdown options */
    li[role="option"] * {
        color: white !important;
        fill: white !important;
    }

    /* Selected option text */
    li[aria-selected="true"] * {
        color: white !important;
    }

    /* Hover option text */
    li[role="option"]:hover * {
        color: white !important;
    }

    /* BaseWeb internal spans */
    li[role="option"] span {
        color: white !important;
    }

    /* SVG icons/emojis inside options */
    li[role="option"] svg {
        fill: white !important;
    }
</style>
""", unsafe_allow_html=True)


class CameraManager:
    """Manages cameras and processing"""
    
    def __init__(self):
        self.cameras = {}
        self.detector = None
        self.db = get_database()
        
    def add_video(self, video_path, name):
        camera_id = len(self.cameras) + 1
        self.cameras[camera_id] = {
            'source': video_path,
            'name': name,
            'type': 'video',
            'frame_num': 0,
            'cap': None,
            'metrics_engine': None,
            'zones': None,
            'last_save_time': time.time()
        }
        return camera_id
    
    def add_webcam(self):
        camera_id = len(self.cameras) + 1
        self.cameras[camera_id] = {
            'source': 0,
            'name': 'Webcam',
            'type': 'webcam',
            'frame_num': 0,
            'cap': None,
            'metrics_engine': None,
            'zones': None,
            'last_save_time': time.time()
        }
        return camera_id
    
    def remove_camera(self, camera_id):
        if camera_id in self.cameras:
            if self.cameras[camera_id]['cap']:
                self.cameras[camera_id]['cap'].release()
            del self.cameras[camera_id]
    
    def get_frame_and_metrics(self, camera_id, risk_engine, context_mode='general'):
        if camera_id not in self.cameras:
            return None, None
        
        cam = self.cameras[camera_id]
        
        if self.detector is None:
            self.detector = PersonDetector()
        
        if cam['cap'] is None or not cam['cap'].isOpened():
            cam['cap'] = cv2.VideoCapture(cam['source'])
            if not cam['cap'].isOpened():
                return None, None
            
            w = int(cam['cap'].get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cam['cap'].get(cv2.CAP_PROP_FRAME_HEIGHT))
            cam['metrics_engine'] = MetricsEngine(w, h)
            
            # BASELINE CALIBRATION
            historical = self.db.get_statistics(camera_id, hours=1)
            if historical.get('has_data', False):
                baseline_data = {
                    'has_data': True,
                    'avg_csi': historical.get('avg_csi', 0),
                    'avg_density': historical.get('avg_density', 0),
                    'avg_movement': 100 - historical.get('avg_csi', 0) * 0.4
                }
                cam['metrics_engine'].set_baseline_from_history(baseline_data)
            
            cam['zones'] = get_zone_boundaries(w, h)
        
        total_frames = int(cam['cap'].get(cv2.CAP_PROP_FRAME_COUNT))
        
        if total_frames > 0:
            cam['frame_num'] = cam['frame_num'] % total_frames
            cam['cap'].set(cv2.CAP_PROP_POS_FRAMES, cam['frame_num'])
        
        ret, frame = cam['cap'].read()
        
        if not ret:
            if total_frames > 0:
                cam['cap'].set(cv2.CAP_PROP_POS_FRAMES, 0)
                cam['frame_num'] = 0
                ret, frame = cam['cap'].read()
            if not ret:
                return None, None
        
        h, w = frame.shape[:2]
        frame = cv2.resize(frame, (config.FRAME_WIDTH, int(h * config.FRAME_WIDTH / w)))
        h, w = frame.shape[:2]
        
        detections = self.detector.detect_people(frame)
        detections = self.detector.track_movement(detections)
        entry_exit = self.detector.track_entry_exit(detections, h)
        
        metrics = cam['metrics_engine'].calculate_csi(detections, cam['zones'])
        metrics.update(entry_exit)
        metrics['camera_id'] = camera_id
        metrics['timestamp'] = datetime.now().strftime("%H:%M:%S")
        metrics['frame_num'] = cam['frame_num']
        metrics['total_frames'] = total_frames
        
        metrics['risk_level'] = get_adjusted_risk_level(metrics['csi'], context_mode)
        
        if config.SHOW_BOUNDING_BOXES:
            frame = self.detector.draw_detections(frame, detections)
        
        frame = draw_zones(frame, cam['zones'])
        
        zone_densities = metrics.get('zone_densities', {})
        for zone in cam['zones']:
            zone_density = zone_densities.get(zone['label'], 0)
            if zone_density > 0.3:
                risk_level = metrics['risk_level']
                frame = highlight_risk_zone(frame, zone, risk_level)
        
        risk_level = metrics['risk_level']
        color = (0, 255, 0) if risk_level == "Stable" else (0, 255, 255) if risk_level == "Unstable" else (0, 0, 255)
        
        cv2.rectangle(frame, (0, 0), (w, 70), (0, 0, 0), -1)
        cv2.putText(frame, f"Camera {camera_id}: {cam['name']}", (10, 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"CSI: {metrics['csi']:.0f} - {risk_level}", (10, 55), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        current_time = time.time()
        if current_time - cam['last_save_time'] >= 1.0:
            self.db.store_metrics(camera_id, cam['name'], metrics, context_mode)
            cam['last_save_time'] = current_time
        
        cam['frame_num'] += config.FRAME_SKIP
        
        return frame, metrics


@st.cache_resource
def get_camera_manager():
    return CameraManager()


def create_premium_gauge(csi, camera_id, context):
    """Create premium gauge"""
    risk_level = get_adjusted_risk_level(csi, context)
    
    if risk_level == "Stable":
        color = "#10b981"
    elif risk_level == "Unstable":
        color = "#f59e0b"
    else:
        color = "#ef4444"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=csi,
        title={'text': f"<b>Camera {camera_id} CSI</b>", 'font': {'size': 22, 'color': '#1a1a1a'}},
        number={'font': {'size': 52, 'color': '#1a1a1a'}},
        delta={'reference': CONTEXT_MODES[context]['csi_stable'], 'increasing': {'color': "#ef4444"}},
        gauge={
            'axis': {'range': [None, 100], 'tickcolor': '#4b5563', 'tickfont': {'color': '#1a1a1a', 'size': 14}},
            'bar': {'color': color, 'thickness': 0.75},
            'bgcolor': "white",
            'borderwidth': 3,
            'bordercolor': "#e5e7eb",
            'steps': [
                {'range': [0, CONTEXT_MODES[context]['csi_stable']], 'color': "#d1fae5"},
                {'range': [CONTEXT_MODES[context]['csi_stable'], CONTEXT_MODES[context]['csi_unstable']], 'color': "#fef3c7"},
                {'range': [CONTEXT_MODES[context]['csi_unstable'], 100], 'color': "#fee2e2"}
            ],
            'threshold': {
                'line': {'color': "#1a1a1a", 'width': 4},
                'thickness': 0.75,
                'value': csi
            }
        }
    ))
    
    fig.update_layout(
        height=320,
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='white',
        font={'color': '#1a1a1a', 'family': 'system-ui'}
    )
    return fig


def render_live_tab(cam_mgr, context_mode):
    """Render live monitoring tab"""
    
    st.markdown("""
    <div class="header-banner">
        <h1 style='margin:0; font-size: 36px;'>🎥 Live Camera Monitoring</h1>
        <p style='margin:10px 0 0 0; font-size: 18px; opacity: 0.95;'>
            Real-time crowd stability analysis with AI-powered risk detection
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    risk_engine = RiskEngine()
    alert_system = get_alert_system()
    all_metrics = []
    all_predictions = []
    camera_frames = {}
    
    for cam_id in cam_mgr.cameras.keys():
        frame, metrics = cam_mgr.get_frame_and_metrics(cam_id, risk_engine, context_mode)
        
        if frame is not None and metrics is not None:
            all_metrics.append(metrics)
            camera_frames[cam_id] = (frame, metrics)
            
            csi_history = cam_mgr.cameras[cam_id]['metrics_engine'].csi_history
            danger_signals = metrics.get('danger_signals', 0)
            sustained_high = metrics.get('sustained_high', False)
            
            prediction = alert_system.analyze_risk_trend(
                list(csi_history),
                danger_signals,
                sustained_high
            )
            all_predictions.append(prediction)
            alert_system.trigger_alert(prediction, cam_id, metrics)
    
    if all_predictions:
        system_risk = alert_system.get_system_wide_risk(all_predictions)
        
        if system_risk['level'] == 'disaster_imminent':
            st.markdown(f"""
            <div class="alert-critical">
                <h2 style='margin: 0; font-size: 28px;'>🚨 SYSTEM CRITICAL ALERT</h2>
                <p style='margin: 15px 0 0 0; font-size: 20px; font-weight: 600;'>
                    {system_risk['cameras_sustained']} camera(s) showing sustained critical conditions!
                </p>
            </div>
            """, unsafe_allow_html=True)
        elif system_risk['level'] == 'high_risk':
            st.markdown(f"""
            <div class="alert-warning">
                <h3 style='margin: 0; font-size: 24px;'>⚠️ SYSTEM WARNING</h3>
                <p style='margin: 12px 0 0 0; font-size: 18px; font-weight: 600;'>
                    {system_risk['cameras_at_risk']} camera(s) at high risk
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    if camera_frames:
        num_cameras = len(camera_frames)
        cols_per_row = 2 if num_cameras > 1 else 1
        
        camera_ids = list(camera_frames.keys())
        for i in range(0, len(camera_ids), cols_per_row):
            cols = st.columns(cols_per_row)
            
            for col_idx, cam_id in enumerate(camera_ids[i:i+cols_per_row]):
                frame, metrics = camera_frames[cam_id]
                
                with cols[col_idx]:
                    risk_level = metrics['risk_level']
                    
                    if risk_level == "Stable":
                        container_class = "camera-stable"
                    elif risk_level == "Unstable":
                        container_class = "camera-unstable"
                    else:
                        container_class = "camera-critical"
                    
                    st.markdown(f'<div class="{container_class}">', unsafe_allow_html=True)
                    
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    st.image(frame_rgb, width=700)
                    
                    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("👥 People", metrics['person_count'])
                    m2.metric("📊 Density", f"{metrics['density']:.3f}")
                    m3.metric("➡️ Entry", f"{metrics.get('entry_rate', 0):.1f}/s")
                    m4.metric("⬅️ Exit", f"{metrics.get('exit_rate', 0):.1f}/s")
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    fig = create_premium_gauge(metrics['csi'], cam_id, context_mode)
                    st.plotly_chart(fig, use_container_width=True, key=f"gauge_{cam_id}_{metrics['frame_num']}")
                    
                    if metrics.get('calibrated'):
                        st.markdown(f"""
                        <div class="alert-info" style="padding: 15px; margin: 15px 0;">
                            <small style="font-size: 14px;">
                                <b>📊 Baseline Active:</b> CSI {metrics['baseline_csi']:.1f} | 
                                System learned normal patterns for this camera
                            </small>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    if metrics.get('sustained_high'):
                        st.markdown("""
                        <div class="alert-critical" style="padding: 18px; margin: 15px 0;">
                            <h4 style='margin: 0; font-size: 18px;'>⚠️ SUSTAINED CRITICAL</h4>
                            <small style="font-size: 14px;">
                                Danger confirmed across multiple frames - not a temporary spike
                            </small>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    advice = get_context_advice(metrics, context_mode)
                    with st.expander("💡 AI Recommendations", expanded=False):
                        for rec in advice:
                            st.markdown(f"**•** {rec}")
                    
                    st.markdown('</div>', unsafe_allow_html=True)


def render_trends_tab(cam_mgr, context_mode):
    """Render historical trends tab"""
    
    st.markdown("""
    <div class="header-banner">
        <h1 style='margin:0; font-size: 36px;'>📈 Historical Analysis & Trends</h1>
        <p style='margin:10px 0 0 0; font-size: 18px; opacity: 0.95;'>
            Data-driven insights from historical crowd patterns
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    db = get_database()
    
    col1, col2 = st.columns([1, 3])
    with col1:
        time_range = st.selectbox(
            "📅 Time Range",
            ["Last 10 minutes", "Last 1 hour", "Last 24 hours"],
            key="time_range"
        )
    
    if "10 minutes" in time_range:
        minutes, hours = 10, None
    elif "1 hour" in time_range:
        minutes, hours = 60, 1
    else:
        minutes, hours = None, 24
    
    if hours:
        df = db.get_metrics_by_timerange(hours=hours)
    else:
        df = db.get_recent_metrics(minutes=minutes)
    
    if df.empty:
        st.markdown("""
        <div class="alert-info" style="padding: 30px; text-align: center;">
            <h2 style='margin: 0; font-size: 28px;'>📊 No Historical Data Yet</h2>
            <p style='margin: 15px 0 0 0; font-size: 18px;'>
                Data is automatically saved every second during live monitoring.<br>
                Start monitoring to build your historical database.
            </p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    st.success(f"📊 Loaded **{len(df)}** data points from {time_range.lower()}")
    
    st.markdown("### 📊 Statistical Summary")
    st.markdown('<div class="stats-card">', unsafe_allow_html=True)
    col_s1, col_s2, col_s3, col_s4 = st.columns(4)
    
    col_s1.metric("Average CSI", f"{df['csi'].mean():.1f}")
    col_s2.metric("Peak CSI", f"{df['csi'].max():.1f}")
    col_s3.metric("Avg People", f"{df['people_count'].mean():.1f}")
    col_s4.metric("Peak People", f"{df['people_count'].max():.0f}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("### 📈 CSI Trend Over Time")
    st.markdown('<div class="stats-card">', unsafe_allow_html=True)
    
    fig = go.Figure()
    
    for cam_id in df['camera_id'].unique():
        cam_data = df[df['camera_id'] == cam_id]
        fig.add_trace(go.Scatter(
            x=cam_data.index,
            y=cam_data['csi'],
            mode='lines+markers',
            name=f"Camera {cam_id}",
            line=dict(width=3),
            marker=dict(size=6)
        ))
    
    mode = CONTEXT_MODES[context_mode]
    fig.add_hline(y=mode['csi_stable'], line_dash="dash", line_color="#10b981", 
                  annotation_text="Stable Threshold")
    fig.add_hline(y=mode['csi_unstable'], line_dash="dash", line_color="#ef4444",
                  annotation_text="Critical Threshold")
    
    fig.update_layout(
        height=420,
        xaxis_title="Time",
        yaxis_title="CSI Score",
        paper_bgcolor='white',
        plot_bgcolor='#f9fafb',
        font={'color': '#1a1a1a', 'family': 'system-ui', 'size': 13},
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("### 👥 People Count Trend")
    st.markdown('<div class="stats-card">', unsafe_allow_html=True)
    
    fig2 = go.Figure()
    
    for cam_id in df['camera_id'].unique():
        cam_data = df[df['camera_id'] == cam_id]
        fig2.add_trace(go.Scatter(
            x=cam_data.index,
            y=cam_data['people_count'],
            mode='lines+markers',
            name=f"Camera {cam_id}",
            fill='tozeroy',
            line=dict(width=2),
            marker=dict(size=5)
        ))
    
    fig2.update_layout(
        height=320,
        xaxis_title="Time",
        yaxis_title="People Count",
        paper_bgcolor='white',
        plot_bgcolor='#f9fafb',
        font={'color': '#1a1a1a', 'family': 'system-ui', 'size': 13},
        hovermode='x unified'
    )
    
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("### 📹 Detailed Camera Analysis")
    if df is None or df.empty:
        st.warning("No historical data available yet.")
        return

    active_camera_ids = sorted(cam_mgr.cameras.keys())

    for cam_id in active_camera_ids:

        with st.expander(f"🎥 Camera {cam_id} Deep Dive", expanded=False):

            try:
                trend_analysis = db.get_trend_analysis(
                    cam_id,
                    minutes if minutes else hours * 60
                )

                if trend_analysis and trend_analysis.get('has_data', False):

                    col_t1, col_t2, col_t3 = st.columns(3)

                    with col_t1:
                        st.metric(
                            "Trend Direction",
                            f"{trend_analysis.get('trend_emoji', '📈')} {trend_analysis.get('trend', 'Stable')}",
                            delta=f"{trend_analysis.get('csi_change', 0):+.1f} points"
                        )

                    with col_t2:
                        st.metric(
                            "Current CSI",
                            f"{trend_analysis.get('current_csi', 0):.1f}"
                        )

                    with col_t3:
                        st.metric(
                            "Peak CSI",
                            f"{trend_analysis.get('max_csi', 0):.1f}"
                        )

                    # Additional insights
                    st.markdown("---")

                    insight_col1, insight_col2 = st.columns(2)

                    with insight_col1:

                        avg_people = trend_analysis.get('avg_people', 0)
                        max_people = trend_analysis.get('max_people', 0)

                        current_csi = trend_analysis.get('current_csi', 0)
                        trend = trend_analysis.get('trend', 'Stable')

                        st.markdown(
                            f"""
                            <div style="
                                background: linear-gradient(
                                    135deg,
                                    #0f172a,
                                    #1e293b
                                );
                                padding: 24px;
                                border-radius: 20px;
                                border: 1px solid rgba(255,255,255,0.08);
                                box-shadow: 0 8px 24px rgba(0,0,0,0.12);
                                color: white;
                                min-height: 240px;
                            ">

                            <h3 style="
                                margin-top:0;
                                margin-bottom:20px;
                                color:white;
                                font-size:1.5rem;
                                font-weight:7s00;
                            ">
                                📊 Camera Insights
                            </h3>

                            <div style="
                                line-height:2.2;
                                font-size:1.08rem;
                                color:#f8fafc;
                                font-weight:500;
                            ">

                            <div>
                                <b style="color:#7dd3fc; font-weight:700;">Average Crowd:</b>
                                <span style="color:#ffffff !important; opacity:1 !important; font-weight:600;">
                                    {avg_people:.1f} people
                                </span>
                            </div>

                            <div>
                                <b style="color:#7dd3fc; font-weight:700;">Peak Crowd:</b>
                                <span style="color:#ffffff !important; opacity:1 !important; font-weight:600;">
                                    {max_people:.1f} people
                                </span>
                            </div>

                            <div>
                                <b style="color:#7dd3fc; font-weight:700;">Current CSI:</b>
                                <span style="color:#ffffff !important; opacity:1 !important; font-weight:600;">
                                    {current_csi:.1f}
                                </span>
                            </div>

                            <div>
                                <b style="color:#7dd3fc; font-weight:700;">Risk Trend:</b>
                                <span style="color:#ffffff !important; opacity:1 !important; font-weight:600;">
                                    {trend}
                                </span>
                            </div>
                            </div>

                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    with insight_col2:
                        st.markdown("#### 🔥 Zone Hotspots")

                        hotspots = db.get_zone_hotspots(
                            cam_id,
                            minutes if minutes else hours * 60
                        )

                        if hotspots and hotspots.get('hotspots'):

                            for zone, density in hotspots['hotspots']:
                                st.markdown(
                                    f"• **{zone}** → Density: `{density:.3f}`"
                                )

                        else:
                            st.info("No significant hotspots detected.")

                else:
                    st.info(
                        f"No detailed historical analysis available yet for Camera {cam_id}. "
                        "Run monitoring longer to accumulate trend data."
                    )

            except Exception as e:
                st.error(f"Camera analysis error: {e}")



def main():
    cam_mgr = get_camera_manager()
    
    # Sidebar with FIXED colors
    st.sidebar.markdown("""
    <div class="sidebar-brand">
        <h1 style='font-size: 32px; margin-bottom: 5px;'>🎥 CSMS</h1>
        <p style='font-size: 16px; opacity: 0.95;'>Premium v5.0</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    
    st.sidebar.markdown("### 🎯 Event Context")
    context_keys = list(CONTEXT_MODES.keys())
    context_labels = [f"{CONTEXT_MODES[k]['icon']} {CONTEXT_MODES[k]['name']}" for k in context_keys]
    
    selected_label = st.sidebar.selectbox(
        "Select event type:",
        context_labels,
        help="Different contexts have different CSI thresholds"
    )
    
    context_mode = context_keys[context_labels.index(selected_label)]
    
    mode_info = CONTEXT_MODES[context_mode]
    st.sidebar.info(f"**{mode_info['description']}**\n\n{mode_info['characteristics']}")
    
    st.sidebar.markdown("---")
    
    st.sidebar.markdown("### ⚙️ Controls")
    auto_play = st.sidebar.checkbox("▶️ Auto-Play", value=True)
    show_boxes = st.sidebar.checkbox("📦 Detection Boxes", value=True)
    config.SHOW_BOUNDING_BOXES = show_boxes
    
    st.sidebar.markdown("---")
    
    st.sidebar.markdown("### 📹 Camera Management")
    
    uploaded_files = st.sidebar.file_uploader(
        "Upload Videos",
        type=['mp4', 'avi', 'mov'],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )
    
    if uploaded_files:
        for video_file in uploaded_files:
            already_added = any(cam['name'] == video_file.name for cam in cam_mgr.cameras.values())
            if not already_added:
                tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                tfile.write(video_file.read())
                tfile.flush()
                cam_id = cam_mgr.add_video(tfile.name, video_file.name)
                st.sidebar.success(f"✅ Camera {cam_id} added")
    
    if st.sidebar.button("📷 Add Webcam", use_container_width=True):
        has_webcam = any(cam['type'] == 'webcam' for cam in cam_mgr.cameras.values())
        if not has_webcam:
            cam_id = cam_mgr.add_webcam()
            st.sidebar.success(f"✅ Webcam added")
            st.rerun()
    
    if st.sidebar.button("🗑️ Clear All Cameras", use_container_width=True):
        for cam_id in list(cam_mgr.cameras.keys()):
            cam_mgr.remove_camera(cam_id)
        st.sidebar.success("✅ All cameras removed")
        st.rerun()
    
    if cam_mgr.cameras:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📹 Active Cameras")
        for cam_id, cam in cam_mgr.cameras.items():
            col1, col2 = st.sidebar.columns([3, 1])
            col1.markdown(f"**🎥 {cam_id}:** {cam['name']}")
            if col2.button("❌", key=f"remove_{cam_id}"):
                cam_mgr.remove_camera(cam_id)
                st.rerun()
    
    if not cam_mgr.cameras:
        st.markdown("""
        <div class="alert-info" style="margin: 80px auto; max-width: 700px; text-align: center; padding: 50px;">
            <h1 style='margin: 0; font-size: 48px;'>👈 Get Started</h1>
            <p style='margin: 25px 0 0 0; font-size: 22px;'>
                Add cameras from the sidebar to begin monitoring crowd stability
            </p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    tab1, tab2 = st.tabs(["📹 Live Feed", "📈 Historical Trends"])
    
    with tab1:
        render_live_tab(cam_mgr, context_mode)
    
    with tab2:
        render_trends_tab(cam_mgr, context_mode)
    
    if auto_play:
        time.sleep(0.05)
        st.rerun()


if __name__ == "__main__":
    main()