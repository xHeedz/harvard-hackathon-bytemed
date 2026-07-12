import streamlit as st
import requests

# 1. Page Configuration (Must be first) - Sets the wide layout
st.set_page_config(page_title="ByteMed Portal", page_icon="⚕️", layout="wide")

# 2. Custom CSS to mimic the sleek UI from your image
st.markdown("""
<style>
    /* Clean up the default Streamlit look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom Card Styling for the final JSON output */
    .status-card {
        background-color: #f8f9fa;
        border-radius: 12px;
        padding: 24px;
        margin-top: 15px;
        margin-bottom: 15px;
        border: 1px solid #e9ecef;
    }
    .status-header {
        font-size: 11px;
        font-weight: bold;
        color: #6c757d;
        letter-spacing: 1px;
        margin-bottom: 15px;
        display: flex;
        justify-content: space-between;
    }
    .status-badge {
        background-color: #d1e7dd;
        color: #0f5132;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 10px;
    }
</style>
""", unsafe_allow_html=True)

# 3. The Sidebar Navigation
with st.sidebar:
    st.markdown("### **ByteMed**\n<span style='color: gray; font-size: 12px;'>Clinic Portal</span>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.button("📋 Triage Queue", use_container_width=True)
    st.button("🕒 Patient History", use_container_width=True)
    st.button("🔬 Lab Monitoring", use_container_width=True)
    st.button("🩺 Specialist Routing", use_container_width=True)
    
    st.markdown("<br><br><br><br><br><br>", unsafe_allow_html=True)
    st.button("⚠️ Emergency Alert", use_container_width=True)

# 4. The Main Header Area
col1, col2 = st.columns([3, 1])
with col1:
    st.title("Patient Intake")
    st.caption("ByteMed AI Assistant")
with col2:
    st.markdown("<br>", unsafe_allow_html=True) # Spacer to align buttons
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        if st.button("🔄 Start Over"):
            st.session_state.messages = []
            st.rerun()
    

st.markdown("---")

# Session State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.session_id = "hackathon-session-001"

# The "Secure Session" Badge
st.markdown("<div style='text-align: center; margin-bottom: 20px;'><span style='background-color: #f1f3f5; padding: 6px 16px; border-radius: 20px; font-size: 11px; font-weight: bold; color: #495057;'>🛡️ SECURE INTAKE SESSION STARTED</span></div>", unsafe_allow_html=True)

# 5. The Chat Interface
# Display all previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# The Chat Input Box
if user_input := st.chat_input("Type your response or use voice input..."):
    
    # Display the user's message immediately
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    # Send to FastAPI backend
    url = "http://127.0.0.1:8000/api/v1/chat"
    payload = {
        "session_id": st.session_state.session_id,
        "chat_history": st.session_state.messages
    }

    try:
        with st.spinner("Assistant is typing..."):
            response = requests.post(url, json=payload).json()

        # If AI is still asking questions...
        if response.get("status") == "in_progress":
            ai_reply = response["reply"]
            st.session_state.messages.append({"role": "assistant", "content": ai_reply})
            with st.chat_message("assistant"):
                st.write(ai_reply)

        # If AI finished and generated the JSON...
        elif response.get("status") == "intake_complete":
            with st.chat_message("assistant"):
                st.write(response["reply"]) 
                
            # --- THE DYNAMIC UI CARDS ---
            master_json = response["master_json"]
            symptoms_str = ", ".join(master_json.get("primary_symptoms", []))
            labs_str = ", ".join(master_json.get("recommended_labs", []))
            
            # Card 1: The Patient Context Breakdown
            st.markdown(f"""
            <div class="status-card">
                <div class="status-header">
                    <span>⚙️ GENERATING PATIENT_CONTEXT</span>
                    <span class="status-badge">COMPLETED</span>
                </div>
                <div style="display: flex; gap: 50px;">
                    <div>
                        <div style="font-size: 10px; color: #6c757d; font-weight: bold; margin-bottom: 5px;">PRIMARY SYMPTOMS</div>
                        <div style="font-weight: 500; font-size: 14px;">{symptoms_str}</div>
                    </div>
                    <div>
                        <div style="font-size: 10px; color: #6c757d; font-weight: bold; margin-bottom: 5px;">RECOMMENDED LABS</div>
                        <div style="font-weight: 500; font-size: 14px;">{labs_str}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Card 2: The Action Card with QR Code
            st.markdown("""
            <div style="border: 1px solid #e9ecef; border-radius: 12px; padding: 20px; display: flex; align-items: center; justify-content: space-between;">
                <div style="display: flex; align-items: center; gap: 15px;">
                    <div style="background-color: #f0f4ff; padding: 10px; border-radius: 8px;">QR</div>
                    <div>
                        <h4 style="margin:0; font-size: 16px;">Hub Updated</h4>
                        <p style="margin:0; color: #6c757d; font-size: 14px;">I've updated your Hub with a QR check-in pass for your lab work.</p>
                    </div>
                </div>
                <button style="background-color: #e6f2ff; color: #0056b3; border: none; padding: 8px 16px; border-radius: 6px; font-weight: bold; cursor: pointer;">View Pass ➔</button>
            </div>
            """, unsafe_allow_html=True)
            
            # Show the actual QR image generated by the backend below the card
            st.markdown("<br>", unsafe_allow_html=True)
            st.image(response["qr_code_url"], width=150)
                
    except Exception as e:
        st.error(f"Backend Error: Check if your uvicorn server is running! Error: {e}")