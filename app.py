import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import os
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
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    
    .result-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 2rem 0;
    }
    
    .input-section {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
    }
    
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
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

def register_user(username, password, email, full_name):
    users = load_users()
    if any(user['username'] == username for user in users):
        return False, "Username already exists"
    
    new_user = {
        'username': username,
        'password': hash_password(password),
        'email': email,
        'full_name': full_name,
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
    status = "Normal"
    diet = "Maintain a balanced diet with enough iodine, protein, and vegetables."
    risk_level = "Low"
    color = "green"
    
    if tsh < 0.4:
        status = "Hyperthyroidism (Low TSH)"
        diet = "Eat more cruciferous vegetables (cabbage, broccoli), avoid too much iodine, and limit caffeine."
        risk_level = "High"
        color = "red"
    elif tsh > 4.0:
        status = "Hypothyroidism (High TSH)"
        diet = "Eat iodine-rich foods (iodized salt, fish, eggs), selenium (nuts), and avoid soy in excess."
        risk_level = "Medium"
        color = "orange"
    else:
        status = "Normal"
        diet = "Maintain a balanced diet, exercise regularly, and get routine check-ups."
        risk_level = "Low"
        color = "green"

    if pregnant:
        status += " (Pregnancy Consideration)"
        diet += " During pregnancy, consult a doctor for thyroid-safe supplements."
        risk_level = "High" if risk_level != "Low" else "Medium"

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
            'registration_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        users.append(default_admin)
        save_users(users)

    # Sidebar Navigation
    with st.sidebar:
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
                
                if st.button("Register", key="reg_btn"):
                    if reg_username and reg_password and reg_email and reg_fullname:
                        success, message = register_user(reg_username, reg_password, reg_email, reg_fullname)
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
        
        # Navigation Tabs - Different for admin vs regular users
        if st.session_state.current_user['username'] == 'admin':
            tab1, tab2, tab3, tab4 = st.tabs(["🏥 Patient Assessment", "📊 Patient History", "🔐 Admin Dashboard", "🤖 AI Assistant"])
        else:
            tab1, tab2, tab3 = st.tabs(["🏥 Patient Assessment", "🔐 Admin Dashboard", "🤖 AI Assistant"])
        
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
                    
                    # Results Display
                    st.markdown(f"""
                    <div class="result-card">
                        <h2>Assessment Results</h2>
                        <h3 style="color: {color};">{status}</h3>
                        <p><strong>Risk Level:</strong> {risk_level}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("### 📊 Test Values Summary")
                        st.metric("T3", f"{t3} ng/dL")
                        st.metric("T4", f"{t4} µg/dL")
                        st.metric("TSH", f"{tsh} mIU/L")
                        
                        if pregnant:
                            st.info(f"🤰 Pregnancy Status: {trimester} Trimester")
                    
                    with col2:
                        st.markdown("### 💡 Recommendations")
                        st.markdown(f"**Diet & Lifestyle:** {diet}")
                        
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
                        'Notes': notes if notes else 'None'
                    }
                    
                    st.session_state.patient_data.append(patient_record)
                    save_patient_data(st.session_state.patient_data)
                    
                    st.success("✅ Assessment saved successfully!")
                     
                else:
                    st.error("Please enter all test values to proceed with the assessment.")
        
        # Tab2: Patient History (Admin only) or Admin Dashboard (Regular users)
        if st.session_state.current_user['username'] == 'admin':
            with tab2:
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
            
            with tab3:
                if st.session_state.current_user['username'] == 'admin':
                    st.markdown("### 🔐 Admin Dashboard")
                    admin_password = st.text_input("Enter Admin Password", type="password")
                    
                    if admin_password == ADMIN_PASSWORD:
                        st.success("Access Granted ✅")
                        
                        # User Management
                        st.markdown("### 👥 User Management")
                        users = load_users()
                        if users:
                            user_df = pd.DataFrame(users)
                            # Hide passwords in display
                            display_df = user_df.copy()
                            display_df['password'] = '***'
                            st.dataframe(display_df, use_container_width=True)
                            
                            # Download users data
                            users_csv = user_df.to_csv(index=False).encode()
                            st.download_button("📥 Download Users Data", users_csv, "users_data.csv")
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
                            
                    else:
                        st.error("Access Denied ❌")
                else:
                    st.warning("⚠️ Admin access required. Only administrators can access this dashboard.")
        else:
            # For regular users, tab2 is the admin dashboard
            with tab2:
                if st.session_state.current_user['username'] == 'admin':
                    st.markdown("### 🔐 Admin Dashboard")
                    admin_password = st.text_input("Enter Admin Password", type="password")
                    
                    if admin_password == ADMIN_PASSWORD:
                        st.success("Access Granted ✅")
                        
                        # User Management
                        st.markdown("### 👥 User Management")
                        users = load_users()
                        if users:
                            user_df = pd.DataFrame(users)
                            # Hide passwords in display
                            display_df = user_df.copy()
                            display_df['password'] = '***'
                            st.dataframe(display_df, use_container_width=True)
                            
                            # Download users data
                            users_csv = user_df.to_csv(index=False).encode()
                            st.download_button("📥 Download Users Data", users_csv, "users_data.csv")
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
                            
                    else:
                        st.error("Access Denied ❌")
                else:
                    st.warning("⚠️ Admin access required. Only administrators can access this dashboard.")
        
        # AI Assistant Tab (for all users)
        if st.session_state.current_user['username'] == 'admin':
            with tab4:
                st.markdown("### 🤖 AI Thyroid Health Assistant")
                st.info("💡 The AI Health Assistant is now available below your thyroid assessment results for immediate help!")
        else:
            with tab3:
                st.markdown("### 🤖 AI Thyroid Health Assistant")
                st.info("💡 The AI Health Assistant is now available below your thyroid assessment results for immediate help!")

if __name__ == "__main__":
    main()
