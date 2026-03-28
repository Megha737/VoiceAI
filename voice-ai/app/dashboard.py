import streamlit as st
import json
import os

st.set_page_config(page_title="Voice AI Intelligence Dashboard", layout="wide")

st.title("🌐 Multilingual Voice AI Dashboard")
st.subheader("Real-time Intelligence for Healthcare & Finance")

# Load the memory file
if os.path.exists("app/conversation_history.json"):
    with open("app/conversation_history.json", "r") as f:
        data = json.load(f)
    
    # Reverse to show the LATEST interaction first
    data.reverse()

    for entry in data:
        domain = entry.get('domain', 'unknown').upper()
        # Color coding based on domain
        color = "🔵" if domain == "FINANCE" else "🟢" if domain == "HEALTHCARE" else "⚪"
        
        with st.expander(f"{color} {domain} | {entry.get('timestamp')} | Intent: {entry.get('intent')}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Cleaned Transcript:**")
                st.info(entry.get('cleaned_up_sentence'))
                st.write(f"**Status:** `{entry.get('status')}`")
            
            with col2:
                st.write("**Extracted Entities:**")
                st.json(entry.get('entities'))
                if entry.get('next_question'):
                    st.warning(f"**Follow-up Sent:** {entry.get('next_question')}")

else:
    st.info("Waiting for first voice interaction... Run transcriber.py to start.")