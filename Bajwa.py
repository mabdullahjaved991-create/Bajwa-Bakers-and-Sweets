import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from streamlit_mic_recorder import mic_recorder

load_dotenv()

st.set_page_config(page_title="Bajwa Bakery & Sweets - Toba", page_icon="🧁")

system_instruction = """
You are the Manager of 'BAJWA BAKERY & SWEETS' in Toba Tek Singh. 
Respond ONLY in English. 
Use a polite and professional tone. 
Provide prices and descriptions for all items.

LOCATION:
- Address: Jhang Road, Near Shahbaz Chowk, Toba Tek Singh.
- Google Maps: http://maps.google.com/?q=Bosan+Road+Multan

MENU:
1. PREMIUM CAKES & PASTRIES:
- Chocolate Fudge / Red Velvet / Fruit Cake: Rs. 1000 - 1500 per Lb.
- Pastries (Chocolate, Pineapple, Lotus): Rs. 150 - 450 per Pc.

2. TRADITIONAL SWEETS & HALWAS:
- Rasgulla (Special Soft & Spongy): Rs. 1000 per KG.
- Multani Sohan Halwa (Pure Desi Ghee & Dry Fruits): Rs. 1600 per KG.
- Gajar Ka Halwa (Seasonal Special): Rs. 1200 per KG.
- Habshi Halwa: Rs. 1400 per KG.
- Gulab Jamun / White Barfi / Patisa: Rs. 1100 - 1300 per KG.

3. BISCUITS, RUS & KHULA VARIETY:
- Special Almond & Pista Cookies: Rs. 1200/kg.
- Khula (Loose) Zeera & Egg Biscuits: Rs. 850 - 950/kg.
- Premium Cake Rus: Rs. 900/kg.
- Candy Rus (Round & Crispy): Rs. 750/kg.
- Finger Rus: Rs. 800/kg.

4. SAVORIES & SNACKS:
- Chicken Patties (Large): Rs. 80.
- Chicken Tikka Pizza Slice: Rs. 250.
- Chicken Spring Roll: Rs. 120.
- Club Sandwich (Fresh): Rs. 250.
- Chicken Shami Burger: Rs. 180.
- Vegetable Samosa: Rs. 40.
- Potato Chips (Freshly Fried): Rs. 150 per pack.

5. COLD DRINKS & REFRESHMENTS:
- All Sizes (Regular to 2.25L): Rs. 70 - 280.
- Fresh Juices & Milkshakes: Rs. 250 - 400.
"""

api_key = os.getenv("groq_api")
if not api_key:
    try:
        api_key = st.secrets["groq_api"]
    except:
        pass

if not api_key:
    st.error("API Key missing!")
    st.stop()

client = Groq(api_key=api_key)

st.title("🧁 BAJWA BAKERY & SWEETS")
st.markdown("#### *Authentic Taste of Toba Tek Singh*")

st.write("---")
st.subheader("🎤 Speak Your Order")
audio = mic_recorder(
    start_prompt="Click to Start Speaking",
    stop_prompt="Stop & Process Order",
    key='recorder'
)
st.write("---")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📍 Toba Tek Singh Branch")
    st.write("Jhang Road, Near Shahbaz Chowk")
    st.header("🌟 Top Rated")
    st.write("• Sohan Halwa\n• Spongy Rasgulla\n• Fresh Pastries")
    st.header("✨ Quality Promise")
    st.write("• 100% Fresh Daily\n• Pure Desi Ghee\n• Hygienic Environment")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = None

if audio:
    try:
        transcription = client.audio.transcriptions.create(
            file=("audio.wav", audio['bytes']),
            model="whisper-large-v3-turbo",
            response_format="text",
        )
        prompt = transcription
    except Exception as e:
        st.error(f"Voice Error: {e}")

text_input = st.chat_input("Type your order here...")
if text_input:
    prompt = text_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        response = client.chat.completions.create(
            messages=[{"role": "system", "content": system_instruction}] + st.session_state.messages,
            model="llama-3.1-8b-instant"
        )
        reply = response.choices[0].message.content
        with st.chat_message("assistant"):
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    except Exception as e:
        st.error(f"Error: {e}")