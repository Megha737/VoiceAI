import re
from mtranslate import translate
from knowledge_base import (
    FINANCE_CLUSTERS, HEALTH_CLUSTERS, SYMPTOMS, 
    FINANCE_SIGNS, HEALTH_SIGNS, REQUIRED_SLOTS, FOLLOW_UP_QUESTIONS
)

def validate_logic_truth(domain, intent, entities):
    """
    The Knowledge Graph 'Truth' Check.
    Flags data that is statistically or logically improbable.
    """
    flags = []
    
    # 1. Healthcare Truth Check
    if domain == "healthcare":
        # Extract age if present (you can add age to your entity extraction later)
        age = entities.get("age")
        symptoms = entities.get("symptoms", [])
        
        # Logic: Pediatric Heart Attack Check
        if age and int(age) < 12 and "chest pain" in symptoms:
            flags.append("High probability of error: Pediatric heart symptoms are rare.")
        
        # Logic: Life-threatening symptom priority
        if any(s in ["chest pain", "breathless", "bleeding"] for s in symptoms):
            entities["priority"] = "URGENT"

    # 2. Financial Truth Check
    if domain == "finance":
        amount = entities.get("value", 0)
        
        # Logic: High-value transaction threshold
        if amount > 100000: # Over 1 Lakh
            flags.append(f"Verification required: Large amount ({amount:,}) exceeds standard voice limit.")
            
        # Logic: Specific Sazaar verification (Prevention of '5-4' vs '54' confusion)
        if "sazaar" in entities.get("unit", "") and amount > 50000:
             entities["needs_double_confirmation"] = True

    return flags

def process_voice_text(transcript):
    # --- Layer 1: Universal Translation ---
    english_text = translate(transcript, "en", "auto").lower()
    
    entities = {}
    domain = "unknown"
    intent = "general_inquiry"
    follow_up = None

    # --- Layer 2: Domain & Intent Logic ---
    is_finance = any(word in english_text for word in FINANCE_SIGNS + sum(FINANCE_CLUSTERS.values(), []))
    is_health = any(word in english_text for word in HEALTH_SIGNS + sum(HEALTH_CLUSTERS.values(), []) + SYMPTOMS)

    if is_finance:
        domain = "finance"
        for key, words in FINANCE_CLUSTERS.items():
            if any(w in english_text for w in words): intent = key
        
        if intent == "security":
            if "card" in english_text: entities["item_to_block"] = "card"
            if "account" in english_text: entities["item_to_block"] = "account"

    elif is_health:
        domain = "healthcare"
        for key, words in HEALTH_CLUSTERS.items():
            if any(w in english_text for w in words): intent = key
        
        found_symptoms = [s for s in SYMPTOMS if s in english_text]
        if found_symptoms: entities["symptoms"] = found_symptoms

    # --- Layer 3: Numeric Engine (Sazaar Logic) ---
    num_match = re.search(r"(\d+)[- ]?(\d+)?\s*(sazaar|hazar|thousand|lakh)", english_text)
    if num_match:
        num_str = num_match.group(1) + (num_match.group(2) if num_match.group(2) else "")
        unit = num_match.group(3)
        entities["value"] = int(num_str) * (1000 if unit in ["sazaar", "hazar", "thousand"] else 100000)
        entities["unit"] = unit

    # --- Layer 4: Slot Filling (Decision Tree) ---
    if intent in REQUIRED_SLOTS:
        for slot in REQUIRED_SLOTS[intent]:
            if slot not in entities:
                follow_up = FOLLOW_UP_QUESTIONS.get(slot, "Could you provide more details?")
                break

    # --- Layer 5: Knowledge Graph 'Truth' Check ---
    truth_violations = validate_logic_truth(domain, intent, entities)
    
    # Final Decision Logic
    final_status = "COMPLETE"
    if follow_up:
        final_status = "PENDING"
    elif truth_violations:
        final_status = "FLAGGED"
        follow_up = f"Warning: {truth_violations[0]} Can you confirm this is correct?"

    return {
        "domain": domain,
        "intent": intent,
        "entities": entities,
        "status": final_status,
        "next_question": follow_up,
        "truth_check_flags": truth_violations,
        "cleaned_up_sentence": english_text.capitalize()
    }