# app/knowledge_base.py

FINANCE_CLUSTERS = {
    "transfer": ["send", "pay", "test", "transfer", "deposit", "give", "move", "bhej", "pathva", "pampandi", "anuppu", "taka"],
    "security": ["block", "stolen", "lost", "fraud", "unauthorized", "stop", "hack"],
    "info": ["balance", "statement", "history", "check", "status", "records"],
    "account": ["kyc", "profile", "update", "link", "aadhaar", "pan", "open"]
}

HEALTH_CLUSTERS = {
    "consultation": ["doctor", "appointment", "visit", "checkup", "meet", "dikhana", "hogabeku"],
    "emergency": ["emergency", "sos", "ambulance", "accident", "critical", "bleeding"],
    "pharmacy": ["medicine", "tablet", "syrup", "pill", "dose", "dawai", "prescription"],
    "lab": ["blood test", "x-ray", "scan", "report", "positive", "negative"]
}

# Unified Symptom List (Cross-language meanings)
SYMPTOMS = [
    "pain", "fever", "cough", "headache", "stomach", "ache", "dard", 
    "noho", "bukhar", "taap", "sir", "chest", "breath"
]

# Keywords that help identify the Domain immediately
FINANCE_SIGNS = ["account", "bank", "money", "rupee", "cash", "sazaar", "hazar", "lakh"]
HEALTH_SIGNS = ["hospital", "clinic", "patient", "health", "body", "sick", "ill"]

# Add this to the bottom of app/knowledge_base.py

# What the AI NEEDS to complete the task
REQUIRED_SLOTS = {
    "transfer": ["value", "recipient"],
    "security": ["item_to_block"], # e.g., Credit Card, Debit Card, Account
    "consultation": ["symptoms"],
    "pharmacy": ["medicine_name"]
}

# Questions to ask if data is missing
FOLLOW_UP_QUESTIONS = {
    "item_to_block": "I understand you want to block your access. Which card or account should I block?",
    "recipient": "Who would you like to send this amount to?",
    "value": "Could you please confirm the amount you want to process?",
    "symptoms": "I've noted the consultation request. Are you experiencing any other symptoms besides what you mentioned?",
    "medicine_name": "Which medicine or prescription are you looking for?"
}