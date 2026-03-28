from faster_whisper import WhisperModel
from processor import process_voice_text
import pyttsx3
from memory import save_to_memory


model = WhisperModel("tiny", device="cpu", compute_type="int8")

def transcribe(audio_path):
    print(f"\n Voice AI is listening to: {audio_path}\n")

    segments, info = model.transcribe(audio_path, beam_size=5, word_timestamps=True)

    print(f"Detected language: {info.language} (confidence: {round(info.language_probability * 100)}%)\n")
    print("--- Transcript ---")

    results = []
    full_text = ""
    low_confidence_words = []

    for segment in segments:
        full_text += segment.text + " "
        if segment.words:
            for word in segment.words:
                confidence = round(word.probability * 100)
                flag = "⚠ LOW" if confidence < 85 else "✓"
                print(f"  {flag}  '{word.word.strip()}'  —  {confidence}%")

                results.append({
                    "word": word.word.strip(),
                    "confidence": confidence,
                    "low_confidence": confidence < 85
                })

                if confidence < 85:
                    low_confidence_words.append(word.word.strip())

    print(f"\n--- Full transcript ---")
    print(full_text.strip())

    # Re-ask logic
    print(f"\n--- Voice AI decision ---")
    if low_confidence_words:
        print(f"⚠ Low confidence detected on: {low_confidence_words}")
        print(f"🤖 Voice AI says: 'I could not clearly hear some words.")
        print(f"   Could you please repeat the amount and details?'")
    else:
        print(f"✓ All words clear! No re-ask needed.")

    return {
        "transcript": full_text.strip(),
        "words": results,
        "needs_reasked": len(low_confidence_words) > 0,
        "unclear_words": low_confidence_words
    }


# Initialize the Speaker
engine = pyttsx3.init()

if __name__ == "__main__":
    # 1. THE EAR (STT)
    audio_result = transcribe("app/test_audio.m4a")
    
    # 2. THE BRAIN (NLP)
    print("\n--- Sending to AI Brain... ---")
    ai_analysis = process_voice_text(audio_result['transcript'])
    
    if ai_analysis:
        # 3. THE MEMORY (Save it!)
        save_to_memory(ai_analysis)

        # 4. PRINT THE REPORT
        print("\n--- AI STRUCTURED REPORT ---")
        print(f"DOMAIN: {ai_analysis.get('domain').upper()}")
        print(f"STATUS: {ai_analysis.get('status')}")
        
        # 5. THE VOICE (Speak the Next Question)
        if ai_analysis.get('status') == "PENDING":
            question = ai_analysis.get('next_question')
            print(f"🤖 AI ASKS: {question}")
            
            # Speak the question out loud
            engine.say(question)
            engine.runAndWait()
        else:
            success_msg = "Information processed successfully. How else can I help?"
            print(f"🤖 AI SAYS: {success_msg}")
            engine.say(success_msg)
            engine.runAndWait()