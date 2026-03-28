from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
import random
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/process")
async def process_voice(file: UploadFile = File(...)):
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Simulated Transcription (In reality, this comes from Whisper)
    # Let's imagine the user said something like "Pay five sazaar"
    raw_text = "pay five sazaar" 
    accuracy_score = random.randint(80, 99) 
    
    if os.path.exists(temp_filename):
        os.remove(temp_filename)

    # --- NEW LOGIC: DETECT SPECIFIC MISSING PARTS ---
    # We check for keywords to see if it's Finance or Healthcare
    is_finance = any(word in raw_text.lower() for word in ["pay", "transfer", "money", "rupees"])
    is_health = any(word in raw_text.lower() for word in ["doctor", "pain", "fever", "sick"])

    # 4. THE 95% ACCURACY ALGORITHM with SPECIFIC RE-ASKING
    if accuracy_score < 95:
        # Determine WHAT is missing
        missing_info = "the sentence"
        domain_label = "Unknown"
        
        if is_finance:
            missing_info = "the amount"
            domain_label = "Finance"
        elif is_health:
            missing_info = "the symptom"
            domain_label = "Healthcare"

        return {
            "status": "PENDING",
            "accuracy": accuracy_score,
            "next_question": f"Accuracy low ({accuracy_score}%). Please say {missing_info} only.",
            "domain": domain_label,
            "intent": "Incomplete",
            "entities": None,
            "cleaned_up_sentence": raw_text
        }
    
    # 5. RESULT: High Accuracy (> 95%)
    return {
        "status": "COMPLETE",
        "accuracy": accuracy_score,
        "domain": "Finance" if is_finance else "Healthcare",
        "intent": "Transfer" if is_finance else "Consultation",
        "entities": {"value": 5000} if is_finance else {"symptom": "fever"},
        "cleaned_up_sentence": "Transfer five thousand rupees to account",
        "next_question": None
    }

if __name__ == "__main__":
    print("🚀 AI-IQ Backend is starting on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)