import database
import streamlit as st
import tensorflow as tf
import numpy as np
import json
import labels
import sms_service
from PIL import Image
import os



def apply_custom_style():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #141e30, #243b55);
        color: white;
        font-family: 'Segoe UI', sans-serif;
    }

    .card {
        background: rgba(255, 255, 255, 0.08);
        padding: 20px;
        border-radius: 15px;
        backdrop-filter: blur(12px);
        box-shadow: 0px 4px 25px rgba(0,0,0,0.6);
        margin-bottom: 20px;
    }

    h1 {
        text-align: center;
        color: #00ffd5;
        font-size: 42px;
    }

    h2 {
        color: #00ffd5;
        text-align: center;
    }

    .small-text {
        text-align:center;
        color: #cccccc;
    }

    .stButton>button {
        background: linear-gradient(90deg, #00c6ff, #0072ff);
        color: white;
        border-radius: 10px;
        padding: 10px;
        border: none;
    }
    </style>
    """, unsafe_allow_html=True)

apply_custom_style()



if "farmer_saved" not in st.session_state:
    st.session_state.farmer_saved = False
if "mobile" not in st.session_state:
    st.session_state.mobile = ""

database.create_tables()



st.sidebar.title("👨‍🌾 Farmer Login")
st.sidebar.markdown("---")

mobile = st.sidebar.text_input("📱 Mobile Number", max_chars=10)

if not mobile or len(mobile) != 10 or not mobile.isdigit():
    st.warning("Enter valid 10-digit mobile number")
    st.stop()

if st.session_state.mobile != mobile:
    st.session_state.farmer_saved = False

st.session_state.mobile = mobile

location = st.sidebar.text_input("📍 Field Location")

if location and not st.session_state.farmer_saved:
    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO farmers (mobile, location) VALUES (?, ?)",
        (mobile, location)
    )

    conn.commit()
    conn.close()
    st.session_state.farmer_saved = True



MODEL_PATH = "src/models/crop_disease_model.h5"
REMEDY_PATH = "src/remedies.json"

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(MODEL_PATH, compile=False)

model = load_model()

with open(REMEDY_PATH, "r") as f:
    remedies = json.load(f)



st.markdown("<h1>🌱 Crop Disease Detection</h1>", unsafe_allow_html=True)
st.markdown("<p class='small-text'>AI Powered Smart Farming Assistant 🚀</p>", unsafe_allow_html=True)



image = None

col1, col2 = st.columns([1,1])

with col1:
    uploaded_file = st.file_uploader("📷 Upload Leaf Image", type=["jpg","jpeg","png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")

with col2:
    if image is not None:
        st.image(image, caption="🖼 Uploaded Image", use_column_width=True)



if image is not None:

    img = image.resize((224,224))
    img_array = np.array(img)/255.0
    img_array = np.expand_dims(img_array, axis=0)

    predictions = model.predict(img_array)
    confidence = float(np.max(predictions))
    predicted_index = int(np.argmax(predictions))
    predicted_class = labels.LABELS[predicted_index]

    CONFIDENCE_THRESHOLD = 0.60


    st.markdown("<h2>📊 Confidence Level</h2>", unsafe_allow_html=True)
    st.progress(int(confidence * 100))

    colA, colB = st.columns(2)
    colA.metric("Confidence", f"{confidence:.2f}")
    colB.metric("Prediction ID", predicted_index)


    st.markdown("<h2>🔍 Prediction Result</h2>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="card">
    <b>🌿 Disease:</b> {predicted_class} <br><br>
    <b>📱 Farmer:</b> {mobile}
    </div>
    """, unsafe_allow_html=True)



    if confidence >= CONFIDENCE_THRESHOLD:
        st.success("✅ Disease Identified")

        st.markdown("<h2>💊 Remedy</h2>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card">
        {remedies.get(predicted_class, "No remedy available")}
        </div>
        """, unsafe_allow_html=True)


        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO predictions (mobile, disease, confidence, remedy)
            VALUES (?, ?, ?, ?)
        """, (mobile, predicted_class, confidence,
              remedies.get(predicted_class, "")))

        conn.commit()
        conn.close()

        sms_service.send_sms(
            mobile,
            f"Disease: {predicted_class}\nConfidence: {confidence:.2f}\nRemedy: {remedies.get(predicted_class, '')}"
        )
        st.success("📩 SMS Sent")



    else:
        st.error("⚠️ Unknown Disease")

        os.makedirs("unknown_images", exist_ok=True)
        path = f"unknown_images/{mobile}_{predicted_index}.jpg"
        image.save(path)

        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO unknown_cases (mobile, image_path, confidence)
            VALUES (?, ?, ?)
        """, (mobile, path, confidence))

        conn.commit()
        conn.close()

        sms_service.send_sms(mobile, "Unknown disease detected")
        st.warning("📩 Sent to experts")



st.markdown("""
<hr>
<p style='text-align:center; color:gray;'>🌾 Smart Agriculture AI System 🚀</p>
""", unsafe_allow_html=True)