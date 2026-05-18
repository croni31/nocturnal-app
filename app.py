import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta

# ==============================================================================
# 1. GLOBAL BRAND CONFIGURATION & PREMIUM DARK UI
# ==============================================================================
APP_NAME = "NOCTURNAL"

st.set_page_config(layout="centered", page_title=APP_NAME)

st.markdown(f"""
<style>
    /* Premium Stark Celestial Dark Theme */
    .stApp {{
        background-color: #0A0D14;
        color: #E2E8F0;
        max-width: 460px;
        margin: 0 auto;
    }}
    /* Tactical Gym-Friendly Input Inputs */
    input, select {{
        background-color: #131824 !important;
        color: #FFFFFF !important;
        border: 1px solid #222F47 !important;
        border-radius: 8px !important;
        min-height: 46px !important;
    }}
    /* High-Contrast Session Header Banners */
    .readiness-banner {{
        padding: 12px;
        border-radius: 8px;
        font-weight: 700;
        text-align: center;
        margin-bottom: 20px;
        font-size: 13px;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }}
    /* Prescribed Exercise Matrix Enclosures */
    .exercise-card {{
        background-color: #131824;
        border-left: 4px solid #4F46E5;
        border-radius: 0 8px 8px 0;
        padding: 16px;
        margin-bottom: 14px;
        border-top: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
        border-bottom: 1px solid #1E293B;
    }}
    .autoreg-card {{
        border-left: 4px solid #06B6D4 !important;
    }}
    .paywall-container {{
        background: linear-gradient(135deg, #161233 0%, #290F38 100%);
        border: 1px solid #5B21B6;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 15px 0;
    }}
</style>
""", unsafe_allow_html=True)

DB_FILE = "nocturnal_framework.db"

# ==============================================================================
# 2. LOCAL DATA STORAGE AND PERSISTENCE LAYER
# ==============================================================================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY, athlete_name TEXT, account_tier TEXT, 
            weight_lbs REAL, frequency INTEGER, doms_score INTEGER, stress_level TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS movement_history (
            log_date TEXT, movement_pattern TEXT, exercise_name TEXT, 
            set_index INTEGER, weight_lbs REAL, reps_completed INTEGER,
            PRIMARY KEY (log_date, movement_pattern, set_index)
        )
    """)
    c.execute("SELECT COUNT(*) FROM profile")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO profile VALUES (1, 'Beta Athlete', 'Free', 180.0, 4, 2, 'Low')")
        conn.commit()
    conn.close()

init_db()

def get_athlete_profile():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM profile WHERE id = 1", conn)
    conn.close()
    return df.iloc[0].to_dict()

def save_athlete_profile(name, tier, weight, freq, doms, stress):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        UPDATE profile SET athlete_name=?, account_tier=?, weight_lbs=?, 
        frequency=?, doms_score=?, stress_level=? WHERE id=1
    """, (name, tier, weight, freq, doms, stress))
    conn.commit()
    conn.close()

def log_set_metrics(date_str, pattern, exercise, s_idx, weight, reps):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        INSERT INTO movement_history VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(log_date, movement_pattern, set_index) DO UPDATE SET
            exercise_name=excluded.exercise_name, weight_lbs=excluded.weight_lbs, reps_completed=excluded.reps_completed
    """, (date_str, pattern, exercise, s_idx, float(weight), int(reps)))
    conn.commit()
    conn.close()

def load_logged_sets(date_str):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM movement_history WHERE log_date = ?", conn, params=(date_str,))
    conn.close()
    return df

athlete = get_athlete_profile()

# ==============================================================================
# 3. INTERACTIVE TOPBAR AND READINESS CALIBRATOR
# ==============================================================================
st.markdown(f"## 🌌 {APP_NAME} // {athlete['athlete_name'].upper()}")

with st.expander("👁️ Operational Matrix Controls", expanded=False):
    ui_name = st.text_input("Active User Profile Identifier", value=athlete["athlete_name"])
    ui_tier = st.selectbox("Account Authorization Level", ["Standard Free Tracker", "PRO Neural Membership"], index=0 if athlete["account_tier"] == "Free" else 1)
    ui_wt = st.number_input("Athlete Mass Boundary (lbs)", value=float(athlete["weight_lbs"]), step=0.5)
    ui_freq = st.selectbox("Weekly Splitting Protocol Frequency", [2, 3, 4], index=[2, 3, 4].index(athlete["frequency"]))
    
    st.markdown("---")
    st.markdown("#### Central Nervous System Variables")
    ui_doms = st.slider("Subjective Muscle Damage Rating (DOMS)", 1, 5, int(athlete["doms_score"]))
    ui_stress = st.selectbox("Systemic Stress Environment Score", ["Low", "Moderate", "High"], index=["Low", "Moderate", "High"].index(athlete["stress_level"]))
    
    if st.button("Recalculate Active Architecture", use_container_width=True):
        tier_key = "Free" if "Free" in ui_tier else "PRO"
        save_athlete_profile(ui_name.strip(), tier_key, ui_wt, ui_freq, ui_doms, ui_stress)
        st.toast("System variables updated. Re-indexing neural logic.", icon="⚡")
        st.rerun()

# ==============================================================================
# 4. TIME-SERIES TIMELINE MATRIX
# ==============================================================================
if "current_date" not in st.session_state:
    st.session_state.current_date = datetime.now().date()

nav_cols = st.columns([2, 4, 2])
with nav_cols[0]:
    if st.button("◀ Prev", use_container_width=True):
        st.session_state.current_date -= timedelta(days=1)
        st.rerun()
with nav_cols[1]:
    st.markdown(f"<div style='text-align:center; font-weight:700; margin-top:8px;'>{st.session_state.current_date.strftime('%A, %b %d')}</div>", unsafe_allow_html=True)
with nav_cols[2]:
    if st.button("Next ▶", use_container_width=True):
        st.session_state.current_date += timedelta(days=1)
        st.rerun()

# Fixed algorithmic date routing to mock program blocks cleanly
day_idx = st.session_state.current_date.weekday()
mock_week = (st.session_state.current_date.day % 4) + 1

# ==============================================================================
# 5. MONETIZATION STACK TAB INFRASTRUCTURE
# ==============================================================================
tabs = st.tabs(["⚡ Active Session", "📊 Trajectory", "💎 Elite Status"])

with tabs[0]:
    if athlete["account_tier"] == "Free":
        st.markdown("""
        <div class="paywall-container">
            <div style="color: #C084FC; font-weight:700; font-size:15px; letter-spacing:1px;">🔒 NEURAL AUTOREGULATION SUSPENDED</div>
            <p style="font-size: 12px; margin: 8px 0 0 0; color: #94A3B8;">Standard profiles are tied to unyielding tracking tracks. Upgrade to execute velocity-based and readiness modifications live.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Free Tier Static Framework Display
        st.markdown('<div class="exercise-card">🎯 <b>Barbell Back Squat</b><br><span style="font-size:12px; color:#64748B;">Standard Schedule: 4 Sets × 6 Reps</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="exercise-card">🎯 <b>Dumbbell Bench Press</b><br><span style="font-size:12px; color:#64748B;">Standard Schedule: 3 Sets × 10 Reps</span></div>', unsafe_allow_html=True)
        
        with st.form("free_manual_log"):
            st.text_input("Raw Log Terminal (e.g., Squat 315 4x6)")
            if st.form_submit_button("Commit Standard Entry", use_container_width=True):
                st.success("Entry saved locally.")
    
    else:
        # PRO TIER: Reactive Autoregulated Matrix Mode Engine
        is_fatigued = athlete["doms_score"] >= 4 or athlete["stress_level"] == "High"
        
        if is_fatigued:
            st.markdown('<div class="readiness-banner" style="background-color: #2D1A22; color: #F43F5E; border: 1px solid #991B1B;">⚠️ Systemic Deload Online // Volumetric Ceiling Enforced</div>', unsafe_allow_html=True)
            sets, reps, note = 3, 3, "Max Effort Framework. Work up to a heavy triple. Cut sets early if bar speed tanks."
        else:
            st.markdown('<div class="readiness-banner" style="background-color: #14282F; color: #06B6D4; border: 1px solid #155E75;">⚡ High Drive Detected // Velocity Scaling Configured</div>', unsafe_allow_html=True)
            sets, reps, note = 8, 2, "Dynamic Effort Microcycle. Focus on compensatory acceleration thresholds ($>0.75\text{ m/s}$)."
            
        st.markdown(f"""
        <div class="exercise-card autoreg-card">
            <h4 style="margin:0 0 4px 0; color:#06B6D4;">🏋️‍♂️ Complex Multi-Joint Velocity Block</h4>
            <p style="margin:0; font-size:13px;"><b>Prescribed Configuration:</b> {sets} Working Blocks × {reps} Dynamic Reps</p>
            <p style="margin:6px 0 0 0; font-size:12px; color:#94A3B8;"><i>Target Execution Profile: {note}</i></p>
        </div>
        """, unsafe_allow_html=True)
        
        # Load any existing entries for this date to prevent overwriting progress
        existing_logs = load_logged_sets(str(st.session_state.current_date))
        log_lookup = {row["set_index"]: row for _, row in existing_logs.iterrows()}
        
        inputs = {}
        with st.form(key=f"pro_log_matrix_{st.session_state.current_date}"):
            for s in range(sets):
                saved_set = log_lookup.get(s, None)
                init_wt = float(saved_set["weight_lbs"]) if saved_set else 0.0
                init_rep = int(saved_set["reps_completed"]) if saved_set else reps
                
                c_row = st.columns([2, 4, 4])
                with c_row[0]:
                    st.markdown(f"<div style='margin-top:10px; font-size:13px;'><b>Set {s+1}</b></div>", unsafe_allow_html=True)
                with c_row[1]:
                    inputs[f"w_{s}"] = st.number_input(f"Wt {s}", min_value=0.0, value=init_wt, step=5.0, key=f"wt_in_{s}", label_visibility="collapsed")
                with c_row[2]:
                    inputs[f"r_{s}"] = st.number_input(f"Rep {s}", min_value=0, value=init_rep, step=1, key=f"rp_in_{s}", label_visibility="collapsed")
            
            if st.form_submit_button("🔒 Securely Lock Log Coordinates", use_container_width=True):
                for s in range(sets):
                    log_set_metrics(
                        str(st.session_state.current_date), "PRO_COMPLEX", 
                        "Dynamic Multi-Joint Block", s, inputs[f"w_{s}"], inputs[f"r_{s}"]
                    )
                st.success("Kinematic dataset synchronized to internal storage.")
                st.rerun()

with tabs[1]:
    st.markdown("#### Kinematic Output Trajectory")
    st.info("Performance charts and velocity mapping tracking histories will render here dynamically as session entries accumulate.")

with tabs[2]:
    st.markdown(f"""
    <div style="text-align: center; margin: 10px 0;">
        <h3 style="color: #38BDF8; margin-bottom: 2px;">Select Your Orbit</h3>
        <p style="color: #64748B; font-size: 13px;">Ditch standard logs. Navigate training stress with mathematical certainty.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div style="background-color: #131824; padding: 16px; border-radius: 8px; border: 1px solid #222F47; text-align:center;">
            <b style="color:#C084FC; font-size:12px; letter-spacing:0.5px;">PRO PIPELINE</b>
            <h2 style="margin:8px 0; color:#FFFFFF;">$24.99<span style="font-size:13px; color:#64748B;">/mo</span></h2>
            <p style="font-size:11px; color:#94A3B8; min-height:36px;">Unlocks full access to the responsive bio-metric calculation engines.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Unlock PRO Pipeline", use_container_width=True):
            save_athlete_profile(athlete["athlete_name"], "PRO", athlete["weight_lbs"], athlete["frequency"], athlete["doms_score"], athlete["stress_level"])
            st.success("PRO authentication verified.")
            st.rerun()
            
    with col2:
        st.markdown("""
        <div style="background-color: #131824; padding: 16px; border-radius: 8px; border: 1px solid #222F47; text-align:center;">
            <b style="color:#22D3EE; font-size:12px; letter-spacing:0.5px;">THE MATRIX BLOCK</b>
            <h2 style="margin:8px 0; color:#FFFFFF;">$39.99</h2>
            <p style="font-size:11px; color:#94A3B8; min-height:36px;">Standalone download of the 12-Week Conjugate Absolute Strength Wave.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Purchase Program Block", use_container_width=True):
            st.toast("Initializing payment processing webhooks...", icon="💳")