import os
import random
import logging
import re
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import google.generativeai as genai

# Initialize Flask app FIRST
app = Flask(__name__, static_folder="static", template_folder=".")
CORS(app)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini (ONLY from env)
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def is_valid_phone(phone):
    return phone.isdigit() and len(phone) == 10


# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, static_folder="static", template_folder=".")
CORS(app)

# Initialize Gemini Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY environment variable is not set. Chat features will not work.")
#GEMINI_API_KEY = "AIzaSyC3EbMmgar-2QMjLqwow65RMMl8IZon2W8"

# In-memory database (for demonstration purposes)
users_db = {}
otp_store = {}

# ==========================================
# Frontend Routes
# ==========================================


@app.route("/")
def home():
    """Serves the main frontend application."""
    return send_from_directory(".", "index.html")

# ==========================================
# Voter Registration API
# ==========================================
@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "Invalid JSON"}), 400

        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        phone = data.get("phone", "").strip()

        if not name or not email or not phone:
            return jsonify({"error": "All fields required"}), 400

        if not is_valid_email(email):
            return jsonify({"error": "Invalid email"}), 400

        if not is_valid_phone(phone):
            return jsonify({"error": "Invalid phone"}), 400

        app_id = f"VOTE-{random.randint(10000,99999)}"

        users_db[app_id] = {
            "name": name,
            "email": email,
            "phone": phone,
            "status": "Pending"
        }

        return jsonify({
            "message": "Registration successful",
            "application_id": app_id
        }), 201

    except Exception as e:
        logger.error(str(e))
        return jsonify({"error": "Server error"}), 500
@app.route("/track/<app_id>", methods=["GET"])
def track(app_id):
    """Tracks the status of a voter application."""
    user = users_db.get(app_id)
    if user:
        return jsonify({
            "application_id": app_id,
            "status": user["status"]
        })
    return jsonify({"error": "Invalid Application ID"}), 404

# ==========================================
# OTP & Authentication API
# ==========================================

@app.route("/send-otp", methods=["POST"])
def send_otp():
    """Sends a mock OTP to the user's email."""
    data = request.get_json() or {}
    email = data.get("email")
    
    if not email:
        return jsonify({"error": "Email is required"}), 400

    otp = random.randint(1000, 9999)
    otp_store[email] = otp

    # In a real app, integrate with an email service here
    logger.info(f"MOCK OTP for {email}: {otp}") 

    return jsonify({
        "message": "OTP sent successfully",
        "mock_otp": otp
    })

@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    """Verifies the provided OTP."""
    data = request.get_json() or {}
    email = data.get("email")
    otp_raw = data.get("otp")
    
    if not email or not otp_raw:
        return jsonify({"error": "Email and OTP are required"}), 400

    try:
        user_otp = int(otp_raw)
    except (ValueError, TypeError):
        return jsonify({"error": "OTP must be numeric"}), 400

    if otp_store.get(email) == user_otp:
        # Clear the OTP after successful verification
        del otp_store[email]
        return jsonify({
            "message": "OTP verified successfully",
            "download_link": "/download-card"
        })
        
    return jsonify({"error": "Invalid OTP"}), 400

@app.route("/download-card", methods=["GET"])
def download_card():
    """Provides the voter ID card for download."""
    # Ensure static/voter_card.pdf exists before returning
    if not os.path.exists(os.path.join("static", "voter_card.pdf")):
        return jsonify({"error": "Voter card not generated yet."}), 404
        
    return send_from_directory("static", "voter_card.pdf", as_attachment=True)

# ==========================================
# AI Assistant API
# ==========================================

def translate_text(text, target_lang):
    try:
        translate_prompt = f"""
Translate the following text into {target_lang}.
STRICT RULES:
- Output ONLY translated text
- No English words
- No explanation

Text:
{text}
"""

        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(translate_prompt)
        translated = response.text.strip() if response.text else text

        # fallback safety
        if not translated:
            return text

        return translated

    except Exception as e:
        print("Translation error:", e)
        return text

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}

    user_input = data.get("message", "").strip()
    selected_lang = data.get("language", "English")

    if not user_input:
        
        return jsonify({"response": "Please ask something about voting."})

    try:
        user_text = user_input.lower()

        # 🎯 CONTEXT DETECTION
        if "how to vote" in user_text or "process" in user_text:
            context = "Explain step-by-step voting process in India."
        elif "register" in user_text:
            context = "Explain how to register as a voter."
        elif "documents" in user_text:
            context = "List required documents for voter registration."
        elif "eligibility" in user_text:
            context = "Explain who can vote in India."
        else:
            context = "Provide general election education."

        # 🌍 LANGUAGE DETECTION INSTRUCTION
        prompt = f"""
You are an AI-powered Smart Election Assistant for India.

Your job is to help users understand election-related processes clearly and simply.

==============================
🚨 STRICT LANGUAGE RULE (VERY IMPORTANT)
==============================
- You MUST respond ONLY in this language: {selected_lang}
- DO NOT use English unless the selected language is English
- DO NOT mix languages
- DO NOT include any English words, phrases, or explanations
- If your response contains even a single English word, you MUST rewrite it fully in {selected_lang}

==============================
📌 TASK
==============================
Answer the user's question in a simple and helpful way.

User Question:
{user_input}

==============================
🧠 RESPONSE STYLE
==============================
- Use simple sentences
- Use step-by-step explanation if needed
- Be clear and polite
- Avoid technical terms

==============================
🔍 SELF-CHECK BEFORE ANSWERING
==============================
Before giving the final answer, verify:
1. Is the response completely in {selected_lang}?
2. Is there any English word present?

If YES → regenerate the response fully in {selected_lang}

==============================
⚠️ SAFETY RULES
==============================
- Do NOT give political opinions
- Only provide factual election-related information
- If unsure, say (in {selected_lang}): refer to official Election Commission website

==============================
📤 OUTPUT RULE
==============================
- Output ONLY the final answer
- No explanation, no translation note
- Only content in {selected_lang}

End the response with an equivalent of:
"Let me know if you need further help!"
(in the same language)
"""

        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)

        base_text = response.text if response.text else "Please ask about voting process."

        if selected_lang == "English":
            final_text = base_text
        else:
            final_text = translate_text(base_text, selected_lang)

        return jsonify({"response": final_text})

    except Exception as e:
        print("ERROR:", e)

        return jsonify({
            "response": "I can help with voting process, registration, and election information."
        })

@app.after_request
def secure_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    return response
# ==========================================
# Server Execution
# ==========================================

"""if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    # Note: host="0.0.0.0" allows external connections (e.g. for Cloud Run)
    app.run(host="0.0.0.0", port=port, debug=True)"""
if __name__ == "__main__":
        port = int(os.environ.get("PORT", 8080))
        app.run(host="0.0.0.0", port=port)