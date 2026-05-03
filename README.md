
# Smart Election Assistant 🇮🇳

![Hackathon Submission](https://img.shields.io/badge/Hackathon-Submission-blue)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![Flask](https://img.shields.io/badge/Flask-Framework-green)
![Gemini](https://img.shields.io/badge/Google-Gemini%20AI-orange)

An AI-powered, multilingual web application designed to simplify the electoral process for Indian citizens. This platform bridges the information gap by providing step-by-step guidance on voter registration, polling station discovery, and documentation verification through an intelligent, voice-enabled chatbot.

---

## 🎯 Problem Statement

India’s electoral process involves 1.4 billion citizens, but many struggle with complex bureaucratic procedures, language barriers, and finding accurate information regarding forms (like Form 6 and Form 6A) and polling booths. This leads to confusion and lower voter turnout, especially among first-time voters and NRIs.

**Solution:** A centralized, AI-driven portal that breaks down complex electoral processes into simple, conversational, and multilingual interactions.

## ✨ Features

- **Multilingual AI Chatbot:** Powered by Google Gemini AI, offering instant support in English, Hindi, Bengali, Marathi, Telugu, Tamil, and Kannada.
- **Voice Recognition (Speech-to-Text):** Users can speak their queries directly to the assistant in their regional language.
- **Text-to-Speech Feedback:** The assistant reads out instructions and guidance aloud for accessibility.
- **Secure Citizen Login & OTP:** Secure access portal with OTP verification for downloading Voter ID cards.
- **Automated Voter Registration:** Streamlined form submission for new voters (Form 6).
- **Context-Aware Assistance:** Dynamically understands queries related to registration, NRI procedures, document requirements, and polling locations.

## 💻 Tech Stack

- **Frontend:** HTML5, Vanilla CSS (Glassmorphism UI), JavaScript
- **Backend:** Python, Flask, Flask-CORS
- **Database:** In-memory mock database (Easily extensible to Cloud SQL/Firestore)
- **Deployment:** Docker, Google Cloud Run

## ☁️ Google Services Used

- **Google Gemini 1.5 Flash API:** The core LLM powering the intelligent, context-aware, and multilingual chatbot.
- **Google Cloud Run:** Fully managed serverless execution environment for scalable production deployment.

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd election
   ```

2. **Install dependencies:**
   ```bash
   pip install flask flask-cors google-genai
   ```

3. **Set your API Key:**
   ```bash
   # Windows (Powershell)
   $env:GEMINI_API_KEY="your_api_key_here"
   
   # Linux/Mac
   export GEMINI_API_KEY="your_api_key_here"
   ```

4. **Run the server:**
   ```bash
   python app.py
   ```
   *The application will be available at `http://localhost:8080`*

---

## 🌐 Deployment (Google Cloud Run)

This application is containerized and ready for Google Cloud Run deployment. 

1. **Build and Submit the Container:**
   ```bash
   gcloud builds submit --tag gcr.io/[PROJECT-ID]/smart-election-assistant
   ```

2. **Deploy to Cloud Run:**
   ```bash
   gcloud run deploy smart-election-assistant \
     --image gcr.io/[PROJECT-ID]/smart-election-assistant \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars GEMINI_API_KEY=your_production_api_key
   ```

3. **Update Frontend:** 
   Update the `BASE_URL` in `index.html` to point to your new Cloud Run service URL.

---

## 🔒 Security & Testing

- **Form Validation:** All inputs (Email, 10-digit Phone numbers) are validated client-side before submission.
- **File Restrictions:** Document uploads strictly enforce accepted mime types (`.pdf, .jpg, .png`).
- **Security Headers:** The Flask backend implements `X-Frame-Options`, `X-Content-Type-Options`, and `X-XSS-Protection` natively.
- **Error Handling:** Robust `try/catch` wrappers around all asynchronous fetch calls to ensure UI stability during API timeouts or failures.
- **Rate Limiting (Future Scope):** Ready to integrate with Google Cloud Armor for DDoS protection and rate-limiting.

---
*Built to empower Democracy. Let me know if you need further help!*
=======
# Election-Guide-Assistant
A smart election assistant that enhances voter awareness and ensures data integrity by combining guided learning with anomaly detection in voter registration.
>>>>>>> 096ee85e7c5faf4a39a40f949f94f9cf18b0f7f5
