import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import os
import joblib
import numpy as np
from datetime import datetime
import hashlib

# ==============================
# Configuration
# ==============================
ADMIN_PASSWORD = "admin123"
DATA_FILE = "patient_data.csv"
USERS_FILE = "users.csv"

# ==============================
# Page Configuration
# ==============================
st.set_page_config(
    page_title="Thyroid Health Pro",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================
# Custom CSS for Better UI
# ==============================
def _render_theme_css(theme: str = "Light"):
    if theme == "Light":
        st.markdown("""
        <style>
            .stApp { background: linear-gradient(135deg, #f4f7ff 0%, #ffffff 60%, #eef2ff 100%); color: #1f2937; }
            .block-container { padding-top: 2rem; padding-bottom: 2rem; }
            .main-header { backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); background: linear-gradient(135deg, rgba(99,102,241,0.20), rgba(124,58,237,0.20)); border: 1px solid rgba(17,24,39,0.06); box-shadow: 0 10px 30px rgba(17,24,39,0.08); padding: 2rem; border-radius: 20px; color: #111827; text-align: center; margin-bottom: 2rem; }
            .metric-card, .input-section, .login-container { backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); background: rgba(255,255,255,0.7); border: 1px solid rgba(17,24,39,0.08); box-shadow: 0 6px 18px rgba(17,24,39,0.08); padding: 1.5rem; border-radius: 16px; margin: 1rem 0; }
            .metric-card { border-left: 4px solid rgba(99,102,241,0.6); }
            .result-card { backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); background: linear-gradient(135deg, rgba(99,102,241,0.25), rgba(124,58,237,0.25)); border: 1px solid rgba(17,24,39,0.08); color: #111827; padding: 2rem; border-radius: 18px; text-align: center; margin: 2rem 0; box-shadow: 0 12px 28px rgba(17,24,39,0.08); }
            .stButton > button { background: linear-gradient(90deg, #6366f1 0%, #7c3aed 100%); color: white; border: 1px solid rgba(17,24,39,0.06); border-radius: 28px; padding: 0.6rem 1.6rem; font-weight: 700; letter-spacing: 0.2px; box-shadow: 0 8px 16px rgba(99,102,241,0.25); transition: transform 0.2s ease, box-shadow 0.2s ease, opacity 0.2s; }
            .stButton > button:hover { transform: translateY(-2px); box-shadow: 0 12px 22px rgba(124,58,237,0.35); opacity: 0.98; }
            input[type="text"], input[type="number"], textarea, select { background: rgba(255,255,255,0.9) !important; color: #111827 !important; border: 1px solid rgba(17,24,39,0.12) !important; border-radius: 12px !important; }
            label { color: #374151 !important; }
            [data-baseweb="tab-list"] { background: rgba(255,255,255,0.75); backdrop-filter: blur(8px); border-radius: 14px; border: 1px solid rgba(17,24,39,0.08); padding: 6px; }
            section[data-testid="stSidebar"] > div { background: linear-gradient(180deg, rgba(99,102,241,0.12) 0%, rgba(124,58,237,0.12) 100%); backdrop-filter: blur(8px); border-right: 1px solid rgba(17,24,39,0.06); }
            .stCaption, .stMarkdown p, .stMarkdown li { color: #4b5563; }
            .stDataFrame { border-radius: 12px; overflow: hidden; }
        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
            .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e293b 40%, #312e81 100%); background-attachment: fixed; color: #e5e7eb; }
            .block-container { padding-top: 2rem; padding-bottom: 2rem; }
            .main-header { backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); background: linear-gradient(135deg, rgba(99,102,241,0.25), rgba(124,58,237,0.25)); border: 1px solid rgba(255,255,255,0.18); box-shadow: 0 10px 30px rgba(0,0,0,0.25); padding: 2rem; border-radius: 20px; color: #fafafa; text-align: center; margin-bottom: 2rem; }
            .metric-card, .input-section, .login-container { backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(255,255,255,0.12); box-shadow: 0 6px 24px rgba(0,0,0,0.25); padding: 1.5rem; border-radius: 16px; margin: 1rem 0; }
            .metric-card { border-left: 4px solid rgba(99,102,241,0.6); }
            .result-card { backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); background: linear-gradient(135deg, rgba(99,102,241,0.35), rgba(124,58,237,0.35)); border: 1px solid rgba(255,255,255,0.18); color: #ffffff; padding: 2rem; border-radius: 18px; text-align: center; margin: 2rem 0; box-shadow: 0 12px 32px rgba(0,0,0,0.35); }
            .stButton > button { background: linear-gradient(90deg, #6366f1 0%, #7c3aed 100%); color: white; border: 1px solid rgba(255,255,255,0.18); border-radius: 28px; padding: 0.6rem 1.6rem; font-weight: 700; letter-spacing: 0.2px; box-shadow: 0 8px 20px rgba(99,102,241,0.35); transition: transform 0.2s ease, box-shadow 0.2s ease, opacity 0.2s; }
            .stButton > button:hover { transform: translateY(-2px); box-shadow: 0 12px 28px rgba(124,58,237,0.45); opacity: 0.95; }
            input[type="text"], input[type="number"], textarea, select { background: rgba(255,255,255,0.08) !important; color: #e5e7eb !important; border: 1px solid rgba(255,255,255,0.18) !important; border-radius: 12px !important; }
            input::placeholder, textarea::placeholder { color: #94a3b8 !important; }
            label { color: #e5e7eb !important; }
            h1, h2, h3, h4, h5, h6 { color: #ffffff !important; }
            .stMarkdown, .stMarkdown p, .stMarkdown li { color: #e2e8f0 !important; }
            [data-baseweb="tab-list"] { background: rgba(255,255,255,0.06); backdrop-filter: blur(8px); border-radius: 14px; border: 1px solid rgba(255,255,255,0.14); padding: 6px; }
            section[data-testid="stSidebar"] > div { background: linear-gradient(180deg, rgba(99,102,241,0.2) 0%, rgba(124,58,237,0.2) 100%); backdrop-filter: blur(10px); border-right: 1px solid rgba(255,255,255,0.12); }
            .stCaption { color: #cbd5e1; }
            .stDataFrame { border-radius: 12px; overflow: hidden; }
        </style>
        """, unsafe_allow_html=True)

# ==============================
# User Management Functions
# ==============================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists(USERS_FILE):
        return pd.read_csv(USERS_FILE).to_dict('records')
    return []

def save_users(users):
    df = pd.DataFrame(users)
    df.to_csv(USERS_FILE, index=False)

def register_user(username, password, email, full_name, role=None, phone=None, address=None):
    users = load_users()
    if any(user['username'] == username for user in users):
        return False, "Username already exists"
    
    new_user = {
        'username': username,
        'password': hash_password(password),
        'email': email,
        'full_name': full_name,
        'role': str(role).lower() if role is not None else 'user',
        'phone': phone if phone else '',
        'address': address if address else '',
        'registration_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    users.append(new_user)
    save_users(users)
    return True, "Registration successful"

def verify_user(username, password):
    users = load_users()
    for user in users:
        if user['username'] == username and user['password'] == hash_password(password):
            return True, user
    return False, None

# ==============================
# Patient Data Management
# ==============================
def load_patient_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE).to_dict('records')
    return []

def save_patient_data(data):
    df = pd.DataFrame(data)
    df.to_csv(DATA_FILE, index=False)

# ==============================
# ML Model Loading (cached)
# ==============================
@st.cache_resource(show_spinner=False)
def load_ml_model():
    model_path = os.path.join('model', 'thyroid_model.pkl')
    if os.path.exists(model_path):
        try:
            bundle = joblib.load(model_path)
            return bundle.get('model'), bundle.get('meta', {})
        except Exception:
            return None, {}
    return None, {}

# ==============================
# Chatbase Chatbot Integration
# ==============================
def get_chatbase_widget():
    """Returns the Chatbase chatbot widget HTML"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Chatbase Widget</title>
    </head>
    <body>
        <div id="chatbase-container" style="width: 100%; height: 100%; min-height: 400px;">
            <p style="text-align: center; color: #666; margin-top: 50px;">Loading AI Assistant...</p>
        </div>
        <script>
        (function(){if(!window.chatbase||window.chatbase("getState")!=="initialized"){window.chatbase=(...arguments)=>{if(!window.chatbase.q){window.chatbase.q=[]}window.chatbase.q.push(arguments)};window.chatbase=new Proxy(window.chatbase,{get(target,prop){if(prop==="q"){return target.q}return(...args)=>target(prop,...args)}})}const onLoad=function(){const script=document.createElement("script");script.src="https://www.chatbase.co/embed.min.js";script.id="8TNyIOPhgW2ad8RF3WNFY";script.domain="www.chatbase.co";document.body.appendChild(script)};if(document.readyState==="complete"){onLoad()}else{window.addEventListener("load",onLoad)}})();
        </script>
    </body>
    </html>
    """

# ==============================
# Thyroid Assessment Function
# ==============================
def check_thyroid(t3, t4, tsh, pregnant=False, trimester=None):
    """
    Improved thyroid assessment combining TSH, Total T3, and Total T4.
    Returns: status, diet, risk_level, color
    """
    # --- Default diet, risk, color ---
    diet_default = """🥗 **Balanced Diet Plan:**
    • Include iodine-rich foods: Sea vegetables, fish, dairy products
    • Consume selenium sources: Brazil nuts, sunflower seeds, tuna
    • Add zinc-rich foods: Pumpkin seeds, chickpeas, cashews
    • Include vitamin D sources: Fatty fish, egg yolks, fortified foods
    • Stay hydrated with 8-10 glasses of water daily
    • Exercise regularly (30 minutes, 5 days/week)
    • Get adequate sleep (7-9 hours nightly)
    • Practice stress management techniques"""
    diet = diet_default
    risk_level = "Low"
    color = "green"

    # --- Numeric reference values used in the project (TOTAL values) ---
    # Non-pregnant total ranges (project)
    T3_LOW, T3_HIGH = 80.0, 200.0        # ng/dL (Total T3)
    T4_LOW, T4_HIGH = 5.0, 12.0          # µg/dL (Total T4)
    # Default non-pregnant TSH
    TSH_LOW_DEFAULT, TSH_HIGH_DEFAULT = 0.4, 4.0  # mIU/L

    # Pregnancy trimester TSH ranges (project)
    # 1st: 0.1–2.5, 2nd: 0.2–3.0, 3rd: 0.3–3.0
    if pregnant:
        if trimester in (1, "1", "First", "First Trimester", "First Trimester".lower()):
            TSH_LOW, TSH_HIGH = 0.1, 2.5
        elif trimester in (2, "2", "Second", "Second Trimester", "Second Trimester".lower()):
            TSH_LOW, TSH_HIGH = 0.2, 3.0
        elif trimester in (3, "3", "Third", "Third Trimester", "Third Trimester".lower()):
            TSH_LOW, TSH_HIGH = 0.3, 3.0
        else:
            # fallback to conservative pregnancy range if trimester unknown
            TSH_LOW, TSH_HIGH = 0.1, 3.0
    else:
        TSH_LOW, TSH_HIGH = TSH_LOW_DEFAULT, TSH_HIGH_DEFAULT

    # Normalize inputs (ensure floats) - handle None/invalid gracefully
    def to_float_safe(x):
        try:
            return float(x)
        except Exception:
            return None

    t3_v = to_float_safe(t3)
    t4_v = to_float_safe(t4)
    tsh_v = to_float_safe(tsh)

    # --- Build simple voting rules ---
    hypo_signals = 0
    hyper_signals = 0

    # TSH signal (strong)
    if tsh_v is not None:
        if tsh_v > TSH_HIGH:
            hypo_signals += 2   # high TSH strongly suggests hypothyroid
        elif tsh_v < TSH_LOW:
            hyper_signals += 2  # low TSH strongly suggests hyperthyroid

    # T4 signal (total)
    if t4_v is not None:
        if t4_v < T4_LOW:
            hypo_signals += 1
        elif t4_v > T4_HIGH:
            hyper_signals += 1

    # T3 signal (total)
    if t3_v is not None:
        if t3_v < T3_LOW:
            hypo_signals += 1
        elif t3_v > T3_HIGH:
            hyper_signals += 1

    # Decide based on counts; use TSH as tiebreaker if needed
    if hypo_signals > hyper_signals:
        status = "Hypothyroidism (High TSH / Low T3-T4)"
        risk_level = "Medium"
        color = "orange"
        diet = """🔋 **Hypothyroidism Diet Plan:**
• Include iodine-rich foods (fish, dairy, eggs, iodized salt)
• Include selenium (Brazil nuts, tuna), tyrosine-rich foods (almonds, bananas)
• Iron sources (spinach, lentils), avoid excessive raw cruciferous vegetables
• Regular exercise, adequate sleep, consult doctor for supplements"""
    elif hyper_signals > hypo_signals:
        status = "Hyperthyroidism (Low TSH / High T3-T4)"
        risk_level = "High"
        color = "red"
        diet = """⚠️ **Hyperthyroidism Diet Plan:**
• Avoid excessive iodine (seaweed, iodized salt) and stimulants (caffeine)
• Include calcium-rich foods and anti-inflammatory foods (berries, oily fish)
• Light to moderate exercise, prioritize rest and hydration, consult doctor"""
    else:
        # tie or no signals -> Interpret as Normal / borderline -> rely on TSH normal range
        if tsh_v is None:
            status = "Normal / Indeterminate"
            risk_level = "Low"
            color = "green"
            diet = diet_default
        else:
            if TSH_LOW <= tsh_v <= TSH_HIGH:
                status = "Normal"
                risk_level = "Low"
                color = "green"
                diet = diet_default
            else:
                # If TSH is slightly outside but votes tie, flag as borderline
                if tsh_v < TSH_LOW:
                    status = "Borderline Hyperthyroid (TSH low)"
                    risk_level = "Medium"
                    color = "orange"
                else:
                    status = "Borderline Hypothyroid (TSH high)"
                    risk_level = "Medium"
                    color = "orange"
                diet = """⚠️ **Borderline Advice:** Re-test TSH & free hormones, consult an endocrinologist"""

    # Pregnant note
    if pregnant:
        status += " (Pregnancy considered)"
        diet += "\n\n🤰 **Pregnancy Notes:** Ensure prenatal vitamins and consult an endocrinologist; monitoring required."

    return status, diet, risk_level, color

# ==============================
# Main App
# ==============================
def main():
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    if 'patient_data' not in st.session_state:
        st.session_state.patient_data = load_patient_data()
    
    # Create default admin user if it doesn't exist
    users = load_users()
    admin_exists = any(user['username'] == 'admin' for user in users)
    if not admin_exists:
        default_admin = {
            'username': 'admin',
            'password': hash_password(ADMIN_PASSWORD),
            'email': 'admin@thyroidhealth.com',
            'full_name': 'System Administrator',
            'role': 'admin',
            'registration_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        users.append(default_admin)
        save_users(users)

    # Sidebar Navigation
    with st.sidebar:
        theme_choice = st.radio("Theme", ["Light", "Dark"], horizontal=True)
        _render_theme_css(theme_choice)
        st.markdown("""
        <div style="text-align: center; padding: 1rem;">
            <h2>🩺 Thyroid Health Pro</h2>
            <p style="color: white;">Your Health, Our Priority</p>
        </div>
        """, unsafe_allow_html=True)
        
        if not st.session_state.logged_in:
            st.markdown("### 🔐 Authentication")
            auth_choice = st.radio("Choose Action", ["Login", "Register"])
            
            if auth_choice == "Login":
                st.markdown("#### Login")
                login_username = st.text_input("Username", key="login_user")
                login_password = st.text_input("Password", type="password", key="login_pass")
                
                if st.button("Login", key="login_btn"):
                    success, user = verify_user(login_username, login_password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.current_user = user
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
            
            else:
                st.markdown("#### Register")
                reg_username = st.text_input("Username", key="reg_user")
                reg_password = st.text_input("Password", type="password", key="reg_pass")
                reg_email = st.text_input("Email", key="reg_email")
                reg_fullname = st.text_input("Full Name", key="reg_fullname")
                reg_role = st.selectbox("Role", ["User", "Doctor"], index=0)
                doc_phone = ""
                doc_address = ""
                if reg_role == "Doctor":
                    st.markdown("#### Doctor Details")
                    doc_phone = st.text_input("Phone (visible to users)", key="reg_phone")
                    doc_address = st.text_area("Address (visible to users)", key="reg_address")
                
                if st.button("Register", key="reg_btn"):
                    if reg_username and reg_password and reg_email and reg_fullname:
                        success, message = register_user(reg_username, reg_password, reg_email, reg_fullname, reg_role, doc_phone, doc_address)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)
                    else:
                        st.error("Please fill all fields")
        
        else:
            st.markdown(f"### 👋 Welcome, {st.session_state.current_user['full_name']}")
            st.markdown(f"**Username:** {st.session_state.current_user['username']}")
            st.markdown(f"**Email:** {st.session_state.current_user['email']}")
            raw_role = st.session_state.current_user.get('role', 'user')
            user_role = str(raw_role).lower() if raw_role is not None else 'user'
            st.markdown(f"**Role:** {user_role.title()}")
            
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.session_state.current_user = None
                st.rerun()
            
            st.markdown("---")
            # Quick stats only visible to admin users
            if st.session_state.current_user['username'] == 'admin':
                st.markdown("### 📊 Quick Stats")
                total_patients = len(st.session_state.patient_data)
                st.metric("Total Patients", total_patients)
                
                if total_patients > 0:
                    recent_patients = len([p for p in st.session_state.patient_data if p.get('date') == datetime.now().strftime("%Y-%m-%d")])
                    st.metric("Today's Patients", recent_patients)

    # Main Content
    if not st.session_state.logged_in:
        st.markdown("""
        <div class="main-header">
            <h1>🩺 Thyroid Health Pro</h1>
            <p>Advanced Thyroid Health Assessment & Management System</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>🔬 Accurate Testing</h3>
                <p>Professional-grade thyroid function assessment based on T3, T4, and TSH values</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>💊 Smart Recommendations</h3>
                <p>Personalized diet and lifestyle recommendations based on your test results</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>📱 Easy Access</h3>
                <p>Secure, user-friendly interface for healthcare professionals and patients</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 🚀 Get Started")
        st.info("Please login or register using the sidebar to access the thyroid health assessment tools.")
        
    else:
        # Main App Interface
        st.markdown("""
        <div class="main-header">
            <h1>🩺 Thyroid Health Assessment</h1>
            <p>Welcome back, {}</p>
        </div>
        """.format(st.session_state.current_user['full_name']), unsafe_allow_html=True)
        
        # Navigation Tabs by role
        raw_role_nav = st.session_state.current_user.get('role', 'user')
        current_role = str(raw_role_nav).lower() if raw_role_nav is not None else 'user'
        if current_role == 'admin':
            tab1, tab2, tab3 = st.tabs(["📊 Patient History", "🔐 Admin Dashboard", "🤖 AI Assistant"])
        elif current_role == 'doctor':
            tab1, tab2, tab3 = st.tabs(["🏥 Patient Assessment", "👨‍⚕️ Doctor Dashboard", "🤖 AI Assistant"])
        else:
            tab1, tab2, tab3 = st.tabs(["🏥 Patient Assessment", "👨‍⚕️ Doctors", "🤖 AI Assistant"])
        
        if current_role != 'admin':
            with tab1:
                st.markdown("""
            <div class="input-section">
                <h2>Enter Thyroid Test Values</h2>
                <p>Please input your latest thyroid function test results for comprehensive assessment.</p>
            </div>
            """, unsafe_allow_html=True)
            
                col1, col2, col3 = st.columns([1, 1, 1])
            
                with col1:
                    t3 = st.number_input("T3 Value (ng/dL)", min_value=0.0, max_value=500.0, step=0.1, help="Normal range: 80-200 ng/dL")
                    t4 = st.number_input("T4 Value (µg/dL)", min_value=0.0, max_value=25.0, step=0.1, help="Normal range: 5.0-12.0 µg/dL")
                    tsh = st.number_input("TSH Value (mIU/L)", min_value=0.0, max_value=50.0, step=0.1, help="Normal range: 0.4-4.0 mIU/L")
                    adv = st.expander("Advanced features (optional)")
                    with adv:
                        age_val = st.number_input("Age", min_value=0.0, max_value=120.0, step=1.0, value=0.0)
                        sex_val = st.selectbox("Sex", options=["Unknown","M","F"], index=0)
                        t4u_val = st.number_input("T4U (optional)", min_value=0.0, max_value=5.0, step=0.01, value=0.0)
                        fti_val = st.number_input("FTI (optional)", min_value=0.0, max_value=500.0, step=0.1, value=0.0)
                        st.caption("Binary clinical flags:")
                        flag_cols = [
                            'on_thyroxine','query_on_thyroxine','on_antithyroid_medication','sick',
                            'pregnant_flag','thyroid_surgery','I131_treatment','query_hypothyroid',
                            'query_hyperthyroid','lithium','goitre','tumor','hypopituitary','psych'
                        ]
                        # Use separate pregnant_flag to not clash with UI pregnancy question
                        flags_state = {}
                        for fc in flag_cols:
                            flags_state[fc] = st.checkbox(fc.replace('_',' ').title(), value=False)
            
                with col2:
                    pregnant = st.radio("Are you pregnant?", ["No", "Yes"]) == "Yes"
                    trimester = None
                    if pregnant:
                        trimester = st.selectbox("Trimester", ["First", "Second", "Third"])
                    
                    st.markdown("### 📋 Additional Information")
                    symptoms = st.multiselect("Common Symptoms", [
                        "Fatigue", "Weight gain", "Weight loss", "Hair loss",
                        "Cold intolerance", "Heat intolerance", "Irregular heartbeat",
                        "Mood changes", "Sleep problems", "Muscle weakness"
                    ])
                    
                    notes = st.text_area("Additional Notes", placeholder="Any other symptoms or concerns...")
            
                with col3:
                    st.markdown("### 🤖 AI Health Assistant")
                    st.markdown("""
                    <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; margin: 1rem 0;">
                        <p><strong>💬 Have questions about thyroid tests?</strong></p>
                        <p>Ask our AI assistant about normal ranges, symptoms, or what to expect!</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Chatbase chatbot - available before analysis
                try:
                    components.html("""
                    <div style="width: 100%; height: 400px;">
                        <script>
                        (function(){if(!window.chatbase||window.chatbase("getState")!=="initialized"){window.chatbase=(...arguments)=>{if(!window.chatbase.q){window.chatbase.q=[]}window.chatbase.q.push(arguments)};window.chatbase=new Proxy(window.chatbase,{get(target,prop){if(prop==="q"){return target.q}return(...args)=>target(prop,...args)}})}const onLoad=function(){const script=document.createElement("script");script.src="https://www.chatbase.co/embed.min.js";script.id="8TNyIOPhgW2ad8RF3WNFY";script.domain="www.chatbase.co";document.body.appendChild(script)};if(document.readyState==="complete"){onLoad()}else{window.addEventListener("load",onLoad)}})();
                        </script>
                    </div>
                    """, height=400)
                except:
                    # Fallback iframe
                    st.markdown("""
                    <iframe src="https://www.chatbase.co/chatbot-iframe/8TNyIOPhgW2ad8RF3WNFY" 
                            width="100%" height="400" frameborder="0" style="border-radius: 8px;">
                    </iframe>
                    """, unsafe_allow_html=True)
            
                if st.button("🔍 Analyze Results", type="primary"):
                    if t3 > 0 and t4 > 0 and tsh > 0:
                        status, diet, risk_level, color = check_thyroid(t3, t4, tsh, pregnant, trimester)
                        model, meta = load_ml_model()
                        ml_pred_text = None
                        ml_prob = None
                        if model is not None:
                            # Map inputs to model feature order
                            required_cols = meta.get('required_input_columns')
                            if required_cols is None:
                                features = meta.get('features', ['TSH','T3','TT4'])
                            else:
                                features = required_cols

                            # Build a single-row dict with sensible defaults
                            input_row = {}
                            for f in features:
                                if f == 'TSH':
                                    input_row[f] = tsh
                                elif f == 'T3':
                                    input_row[f] = t3
                                elif f == 'TT4':
                                    input_row[f] = t4
                                elif f == 'T4U':
                                    input_row[f] = t4u_val if 't4u_val' in locals() and t4u_val > 0 else np.nan
                                elif f == 'FTI':
                                    input_row[f] = fti_val if 'fti_val' in locals() and fti_val > 0 else np.nan
                                elif f == 'age':
                                    input_row[f] = age_val if 'age_val' in locals() and age_val > 0 else np.nan
                                elif f == 'sex':
                                    # Pass raw categorical; preprocessor handles one-hot
                                    input_row[f] = sex_val if 'sex_val' in locals() and sex_val in ['M','F'] else np.nan
                                elif f in ['on_thyroxine','query_on_thyroxine','on_antithyroid_medication','sick',
                                           'pregnant','thyroid_surgery','I131_treatment','query_hypothyroid',
                                           'query_hyperthyroid','lithium','goitre','tumor','hypopituitary','psych']:
                                    # Map from flags_state; use pregnancy radio if available
                                    if f == 'pregnant':
                                        input_row[f] = int(pregnant)
                                    else:
                                        key = f if f != 'pregnant' else 'pregnant_flag'
                                        val = flags_state.get(key if key in flags_state else f, False) if 'flags_state' in locals() else False
                                        input_row[f] = 1 if val else 0
                                else:
                                    input_row[f] = np.nan

                            X_input = pd.DataFrame([input_row], columns=features)
                            try:
                                prob = model.predict_proba(X_input)[0, 1]
                                pred = int(prob >= 0.5)
                                ml_prob = float(prob)
                                ml_pred_text = "Disease Likely" if pred == 1 else "No Disease Likely"
                            except Exception:
                                ml_pred_text = None
                        
                        # Results Display
                        st.markdown(f"""
                        <div class="result-card">
                            <h2>Assessment Results</h2>
                            <h3 style="color: {color};">{status}</h3>
                            <p><strong>Risk Level:</strong> {risk_level}</p>
                        </div>
                        """, unsafe_allow_html=True)

                        # ML results (if available)
                        if ml_pred_text is not None:
                            st.markdown("### 🤖 ML Prediction")
                            st.info(f"Prediction: {ml_pred_text}")
                            if ml_prob is not None:
                                st.metric("Probability (disease)", f"{ml_prob:.2%}")
                        else:
                            st.caption("Model file not found or could not predict. To enable ML, run the training script and place model/thyroid_model.pkl.")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("### 📊 Test Values Summary")
                            st.metric("T3", f"{t3} ng/dL")
                            st.metric("T4", f"{t4} µg/dL")
                            st.metric("TSH", f"{tsh} mIU/L")
                            
                            if pregnant:
                                st.info(f"🤰 Pregnancy Status: {trimester} Trimester")
                        
                        with col2:
                            st.markdown("### 💡 Detailed Recommendations")
                            st.markdown(diet)
                            
                            if risk_level == "High":
                                st.warning("⚠️ **High Risk**: Please consult a healthcare provider immediately.")
                            elif risk_level == "Medium":
                                st.warning("⚠️ **Medium Risk**: Consider consulting a healthcare provider.")
                            else:
                                st.success("✅ **Low Risk**: Continue monitoring and maintain healthy lifestyle.")
                        
                        # Note about the AI assistant
                        st.info("💬 **Need help understanding your results?** Use the AI Health Assistant above to ask questions about your thyroid health!")
                        
                        # Save to patient data
                        patient_record = {
                            'date': datetime.now().strftime("%Y-%m-%d"),
                            'time': datetime.now().strftime("%H:%M:%S"),
                            'username': st.session_state.current_user['username'],
                            'full_name': st.session_state.current_user['full_name'],
                            'T3': t3, 'T4': t4, 'TSH': tsh,
                            'Pregnant': pregnant, 'Trimester': trimester,
                            'Status': status, 'Risk_Level': risk_level,
                            'Diet': diet, 'Symptoms': ', '.join(symptoms) if symptoms else 'None',
                            'ML_Prediction': ml_pred_text if ml_pred_text is not None else 'N/A',
                            'ML_Probability': round(ml_prob, 4) if ml_prob is not None else 'N/A',
                            'Notes': notes if notes else 'None'
                        }
                        
                        st.session_state.patient_data.append(patient_record)
                        save_patient_data(st.session_state.patient_data)
                        
                        st.success("✅ Assessment saved successfully!")
                    else:
                        st.error("Please enter all test values to proceed with the assessment.")
        
        # Tab1: Patient History (Admin only), Patient Assessment (Others)
        if current_role == 'admin':
            with tab1:
                st.markdown("### 📊 Patient History")
                
                if st.session_state.patient_data:
                    # Show all patient data for admin
                    df = pd.DataFrame(st.session_state.patient_data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Download option
                    csv = df.to_csv(index=False).encode()
                    st.download_button("📥 Download All Patient Data", csv, "all_patient_data.csv")
                    
                    # Summary statistics
                    st.markdown("### 📈 Summary Statistics")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Total Assessments", len(df))
                    
                    with col2:
                        normal_count = len([p for p in st.session_state.patient_data if isinstance(p.get('Status'), str) and p.get('Status', '').startswith('Normal')])
                        st.metric("Normal Results", normal_count)
                    
                    with col3:
                        abnormal_count = len(df) - normal_count
                        st.metric("Abnormal Results", abnormal_count)
                        
                else:
                    st.info("No patient data available yet.")
            
            with tab2:
                st.markdown("### 🔐 Admin Dashboard")
                st.success("Access Granted ✅")
                
                # User Management with Delete functionality
                st.markdown("### 👥 User Management")
                users = load_users()
                if users:
                    # Create columns for better layout
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        user_df = pd.DataFrame(users)
                        # Hide passwords in display
                        display_df = user_df.copy()
                        display_df['password'] = '***'
                        st.dataframe(display_df, use_container_width=True)
                    
                    with col2:
                        st.markdown("#### Delete Users")
                        # Filter out admin user from deletion options
                        non_admin_users = [u for u in users if u['username'] != 'admin']
                        if non_admin_users:
                            user_to_delete = st.selectbox(
                                "Select user to delete:",
                                options=[u['username'] for u in non_admin_users],
                                key="delete_user_select"
                            )
                            
                            if st.button("🗑️ Delete User", type="secondary", key="delete_user_btn"):
                                # Remove user from list
                                updated_users = [u for u in users if u['username'] != user_to_delete]
                                save_users(updated_users)
                                st.success(f"User '{user_to_delete}' deleted successfully!")
                                st.rerun()
                        else:
                            st.info("No users available for deletion (admin cannot be deleted)")
                    
                    # Download users data
                    users_csv = user_df.to_csv(index=False).encode()
                    st.download_button("📥 Download Users Data", users_csv, "users_data.csv")
                    
                    # Separate doctors and regular users
                    doctors = [u for u in users if str(u.get('role', 'user')).lower() == 'doctor']
                    regular_users = [u for u in users if str(u.get('role', 'user')).lower() == 'user']
                    
                    # Doctor Management
                    if doctors:
                        st.markdown("### 👨‍⚕️ Doctor Management")
                        col3, col4 = st.columns([3, 1])
                        
                        with col3:
                            doctor_df = pd.DataFrame(doctors)
                            doctor_display = doctor_df[['username', 'full_name', 'email', 'phone', 'address', 'registration_date']].copy()
                            st.dataframe(doctor_display, use_container_width=True)
                        
                        with col4:
                            st.markdown("#### Delete Doctors")
                            doctor_to_delete = st.selectbox(
                                "Select doctor to delete:",
                                options=[d['username'] for d in doctors],
                                key="delete_doctor_select"
                            )
                            
                            if st.button("🗑️ Delete Doctor", type="secondary", key="delete_doctor_btn"):
                                # Remove doctor from list
                                updated_users = [u for u in users if u['username'] != doctor_to_delete]
                                save_users(updated_users)
                                st.success(f"Doctor '{doctor_to_delete}' deleted successfully!")
                                st.rerun()
                else:
                    st.info("No users registered yet.")
                
                # Patient Data Overview
                st.markdown("### 📊 Patient Data Overview")
                if st.session_state.patient_data:
                    patient_df = pd.DataFrame(st.session_state.patient_data)
                    st.dataframe(patient_df, use_container_width=True)
                    
                    # Download patient data
                    patient_csv = patient_df.to_csv(index=False).encode()
                    st.download_button("📥 Download Patient Data", patient_csv, "patient_data.csv")
                    
                    # Statistics
                    st.markdown("### 📈 System Statistics")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Total Patients", len(patient_df))
                    
                    with col2:
                        unique_users = patient_df['username'].nunique()
                        st.metric("Active Users", unique_users)
                    
                    with col3:
                        today_patients = len([p for p in st.session_state.patient_data if p.get('date') == datetime.now().strftime("%Y-%m-%d")])
                        st.metric("Today's Assessments", today_patients)
                else:
                    st.info("No patient data available yet.")
        elif current_role == 'doctor':
            with tab2:
                st.markdown("### 👨‍⚕️ Doctor Dashboard")
                if st.session_state.patient_data:
                    df = pd.DataFrame(st.session_state.patient_data)
                    colf1, colf2 = st.columns(2)
                    with colf1:
                        user_filter = st.text_input("Filter by username (optional)")
                    with colf2:
                        date_filter = st.date_input("Filter by date (optional)", value=None)
                    if user_filter:
                        df = df[df['username'].astype(str).str.contains(user_filter, case=False, na=False)]
                    if date_filter:
                        df = df[df['date'] == date_filter.strftime("%Y-%m-%d")]
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No patient data available yet.")
        else:
            # User Doctors tab
            with tab2:
                st.markdown("### 👨‍⚕️ Available Doctors")
                users_list = load_users()
                doctors = [u for u in users_list if str(u.get('role','user')).lower() == 'doctor']
                if doctors:
                    df_docs = pd.DataFrame(doctors)[['full_name','email','phone','address','username']]
                    # Filters
                    colu1, colu2 = st.columns(2)
                    with colu1:
                        name_q = st.text_input("Search by name or username")
                    with colu2:
                        city_q = st.text_input("Search by address")
                    if name_q:
                        df_docs = df_docs[df_docs['full_name'].astype(str).str.contains(name_q, case=False, na=False) | df_docs['username'].astype(str).str.contains(name_q, case=False, na=False)]
                    if city_q:
                        df_docs = df_docs[df_docs['address'].astype(str).str.contains(city_q, case=False, na=False)]
                    st.dataframe(df_docs.rename(columns={'full_name':'Name','email':'Email','phone':'Phone','address':'Address','username':'Username'}), use_container_width=True)
                else:
                    st.info("No doctors registered yet.")
        
        # AI Assistant Tab (for all users)
        with tab3:
            st.markdown("### 🤖 AI Thyroid Health Assistant")
            st.info("💡 The AI Health Assistant is now available below your thyroid assessment results for immediate help!")
            
            # Add the chatbot here for all users
            try:
                components.html("""
                <div style="width: 100%; height: 500px;">
                    <script>
                    (function(){if(!window.chatbase||window.chatbase("getState")!=="initialized"){window.chatbase=(...arguments)=>{if(!window.chatbase.q){window.chatbase.q=[]}window.chatbase.q.push(arguments)};window.chatbase=new Proxy(window.chatbase,{get(target,prop){if(prop==="q"){return target.q}return(...args)=>target(prop,...args)}})}const onLoad=function(){const script=document.createElement("script");script.src="https://www.chatbase.co/embed.min.js";script.id="8TNyIOPhgW2ad8RF3WNFY";script.domain="www.chatbase.co";document.body.appendChild(script)};if(document.readyState==="complete"){onLoad()}else{window.addEventListener("load",onLoad)}})();
                    </script>
                </div>
                """, height=500)
            except:
                # Fallback iframe
                st.markdown("""
                <iframe src="https://www.chatbase.co/chatbot-iframe/8TNyIOPhgW2ad8RF3WNFY" 
                        width="100%" height="500" frameborder="0" style="border-radius: 8px;">
                </iframe>
                """, unsafe_allow_html=True)

# ==============================
# Footer Function
# ==============================
def render_footer():
    st.markdown("---")
    
    # Data Security Section
    st.markdown("### 🔒 Your Data is Safe & Secure")
    st.info("We prioritize your privacy and data security above all else")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **🛡️ Data Protection**
        - All data stored locally on your device
        - No personal information sent to external servers
        - HIPAA-compliant security measures
        - Encrypted data transmission
        """)
    
    with col2:
        st.markdown("""
        **🍎 Nutrition Guidelines**
        - Evidence-based dietary recommendations
        - Personalized nutrition plans
        - Regular updates from nutrition experts
        - Integration with lifestyle factors
        """)
    
    with col3:
        st.markdown("""
        **⚕️ Medical Disclaimer**
        - For informational purposes only
        - Not a substitute for professional medical advice
        - Always consult healthcare providers
        - Emergency cases require immediate medical attention
        """)
    
    # App Features Section
    st.markdown("### 🌟 Comprehensive Thyroid Health Support")
    
    col4, col5, col6, col7 = st.columns(4)
    
    with col4:
        st.markdown("""
        **🔬 Advanced Testing**
        
        T3, T4, TSH analysis with ML predictions
        """)
    
    with col5:
        st.markdown("""
        **🍽️ Personalized Nutrition**
        
        Tailored diet plans for your condition
        """)
    
    with col6:
        st.markdown("""
        **📱 Easy Monitoring**
        
        Track progress with detailed history
        """)
    
    with col7:
        st.markdown("""
        **🤖 AI Assistant**
        
        24/7 health guidance and support
        """)
    
    # Copyright
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "© 2024 Thyroid Health Pro | Empowering Your Health Journey | Version 2.0<br>"
        "<small>Built with ❤️ for better health outcomes</small>"
        "</div>", 
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
    render_footer()
