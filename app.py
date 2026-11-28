import streamlit as st
from google import genai
import json
import os

# 1. Connect AI API (Keep the quotes around your key)
client = genai.Client(api_key=st.secrets["Gemini_api_key"])

st.title("Highlighter & Universal Translator")

# 2. Load saved rules from rules.json
if os.path.exists("rules.json"):
    with open("rules.json", "r", encoding="utf-8") as f:
        rules = json.load(f)
else:
    rules = {}

# 3. Train your database (Add new rules permanently)
with st.expander("➕ Add a New Rule to Database"):
    col1, col2 = st.columns(2)
    with col1:
        wrong_word = st.text_input("AI mistake / source term:")
    with col2:
        right_word = st.text_input("Correct replacement:")
        
    if st.button("Save Rule"):
        if wrong_word and right_word:
            rules[wrong_word] = right_word
            with open("rules.json", "w", encoding="utf-8") as f:
                json.dump(rules, f, ensure_ascii=False, indent=4)
            st.success(f"Saved: '{wrong_word}' -> '{right_word}'")

# 4. Main Translator & Rule Fixer
user_text = st.text_area("Paste text to translate:", height=150)
user_lang = st.selectbox("Target language:", ["Azerbaijani", "Russian", "English"])

def translate_and_fix(x, y):
    prompt = f"""
    Translate the following text into {y}.
    Strictly follow these terminology rules if applicable: {rules}
    Return ONLY the translated text without extra comments.
    
    Text: {x}
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    result = response.text
    
    fixed_count = 0
    for wrong, right in rules.items():
        if wrong in result:
            result = result.replace(wrong, right)
            fixed_count = fixed_count + 1
            
    return result, fixed_count

if st.button("Translate & Fix", type="primary"):
    if user_text:
        final_text, total_fixed = translate_and_fix(user_text, user_lang)
        st.subheader("Finished Result:")
        st.write(final_text)
        st.success(f"{total_fixed} hard rules enforced! ({len(rules)} total rules in database)")
    else:
        st.warning("Please paste some text first.")
