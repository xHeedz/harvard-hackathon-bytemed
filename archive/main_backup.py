import os
import requests # Added this so we can send data to n8n
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import google.generativeai as genai

# ==========================================
# 1. SETUP & CONFIGURATION
# ==========================================
app = FastAPI(title="Pre-Diagnostic Handshake API (Gemini)")

# Configure the Gemini SDK with your API key
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

# ==========================================
# 2. DEFINE THE DATA MODELS (PYDANTIC)
# ==========================================

class ChatMessage(BaseModel):
    role: str # Will be 'user' or 'assistant' from the frontend
    content: str

class IntakeRequest(BaseModel):
    session_id: str
    chat_history: List[ChatMessage]

# The JSON structure Gemini must output at the end
class PatientContext(BaseModel):
    age: int = Field(description="The patient's age")
    primary_symptoms: List[str] = Field(description="List of current symptoms")
    duration: str = Field(description="How long the symptoms have been present")
    medical_history: str = Field(description="Existing conditions or medications")
    family_history: str = Field(description="Family history of chronic illnesses")
    recommended_labs: List[str] = Field(description="Suggested labs (e.g., CBC, Thyroid Panel)")

# ==========================================
# 3. CONFIGURE THE GEMINI MODEL
# ==========================================

# UPDATED: We force the AI to ask deeper medical questions now
SYSTEM_PROMPT = """
You are an empathetic, highly efficient clinical triage AI. 
Your goal is to collect a complete Patient_Context. You must collect:
1. Age
2. Current Symptoms and duration
3. **At least ONE clarifying medical question** about their specific symptom (e.g., "On a scale of 1-10, how severe is the pain?", "Does anything make it better or worse?", or "Do you have any associated symptoms like fever or nausea?").
4. Personal and Family Medical history.

CRITICAL RULES:
- Ask 1 or 2 questions at a time. Keep it conversational and natural.
- Do NOT call the tool until you have asked your clarifying medical question and received an answer.
- Once you have successfully gathered all information, you MUST trigger the 'PatientContext' tool.
"""

# Initialize Gemini, giving it the Pydantic class as a tool natively
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction=SYSTEM_PROMPT,
    tools=[PatientContext] 
)

# ==========================================
# 4. THE API ENDPOINT
# ==========================================

@app.post("/api/v1/chat")
async def process_intake(request: IntakeRequest):
    # Convert standard frontend chat format to Gemini's expected format
    formatted_history = []
    for msg in request.chat_history:
        # Gemini uses "model" instead of "assistant"
        role = "model" if msg.role == "assistant" else "user"
        formatted_history.append({"role": role, "parts": [msg.content]})

    try:
        # Send the chat history to Gemini
        response = model.generate_content(formatted_history)
        
        # Check if Gemini decided it was time to call the tool
        if response.candidates and response.candidates[0].content.parts:
            part = response.candidates[0].content.parts[0]
            
            if part.function_call:
                # Gemini successfully triggered the tool! Extract the JSON data.
                # Let Pydantic automatically clean up Google's weird data types into pure Python
                clean_data = PatientContext(**dict(part.function_call.args))
                patient_context_dict = clean_data.model_dump()
                
                # ==========================================
                # NEW: FIRE THE WEBHOOK TO n8n
                # ==========================================
                # Replace this with your actual n8n Webhook URL when you are ready
                N8N_WEBHOOK_URL = "http://localhost:5678/webhook-test/intake"
                try:
                    requests.post(N8N_WEBHOOK_URL, json=patient_context_dict)
                    print("✅ Data successfully sent to n8n!")
                except Exception as e:
                    print(f"⚠️ n8n Webhook failed: {e}")
                
                # Ask Gemini to dynamically write the simplified response based on the labs
                labs_needed = ", ".join(patient_context_dict.get("recommended_labs", []))
                
                # Fallback just in case Gemini doesn't recommend any specific labs
                if not labs_needed:
                    labs_needed = "a general physical exam"
                    
                closing_prompt = f"Write a friendly, empathetic 1-sentence message telling the patient that based on their symptoms, they likely need: {labs_needed}. Tell them to visit a partner clinic."
                
                # Generate the dynamic text
                dynamic_reply = model.generate_content(closing_prompt).text
                
                # NEW: Generate the Secure QR Code URL pointing to an actual web link
                # ==========================================
                # THE FIX: POINT THE QR TO YOUR LAPTOP'S IP
                # ==========================================
                # Replace this with the IPv4 address you found in ipconfig!
                YOUR_LAPTOP_IP = "192.168.1.191"
                
                qr_target_url = f"http://{YOUR_LAPTOP_IP}:8502/?session={request.session_id}"
                qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={qr_target_url}"

                return {
                    "status": "intake_complete",
                    "reply": dynamic_reply,
                    "qr_code_url": qr_url,
                    "master_json": patient_context_dict
                }

            # If no function call, Gemini is just asking the next question
            return {
                "status": "in_progress",
                "reply": part.text,
                "master_json": None
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))