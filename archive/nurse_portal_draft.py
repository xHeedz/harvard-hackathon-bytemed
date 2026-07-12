import streamlit as st

st.set_page_config(page_title="Triage Dashboard", page_icon="👩‍⚕️", layout="wide")

# UI Header
st.markdown("### 👩‍⚕️ ByteMed Clinic Portal")
st.title("Zero-Wait Triage Dashboard")
st.markdown("---")

session_id = st.query_params.get("session")

if session_id:
    st.success(f"✅ Patient Check-in Verified: {session_id}")
    
    # Matching your screenshot's layout
    st.warning("⚠️ **Age:** 19")
    st.error("🚨 **Chief Complaint:** Stomach Ache (Duration: 1 week)")
    st.info("📝 **Medical History:** Clean history reported")

    st.markdown("## AI Triage Assessment")
    
    # FIX: Added 'color: #1a1a1a' to ensure text is visible in Dark Mode
    st.markdown("""
    <div style='background-color: #ffffff; padding: 25px; border-radius: 15px; border: 1px solid #dee2e6; color: #1a1a1a;'>
        <h4 style='color: #0d6efd; margin-top: 0;'>📋 Stream B: Clinical Translation</h4>
        <p><i>The AI has processed the casual input into standardized terms:</i></p>
        <ul style='font-size: 16px; line-height: 1.6;'>
            <li><b>Standardized Term:</b> Epigastric Abdominal Pain</li>
            <li><b>Severity Assessment:</b> Acute / Non-Emergency</li>
            <li><b>Pre-Authorized Labs:</b> CBC, CMP, and Thyroid Panel</li>
        </ul>
        <hr>
        <p style='font-size: 14px;'><b>Nurse Note:</b> Patient reports "stomach ache," clinically translated to epigastric distress for triage priority.</p>
    </div>
    """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Approve Intake & Route to Lab ➔", type="primary", use_container_width=True):
        st.balloons()
        st.success("Triage Approved. Patient notified via Hub.")
else:
    st.info("👋 Welcome, Nurse. Please scan a patient QR code to begin triage.")