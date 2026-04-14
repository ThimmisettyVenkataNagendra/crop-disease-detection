import streamlit as st
import sqlite3
from PIL import Image
import sms_service


DB_NAME = "crop_disease.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

st.title("🧪 Lab Expert Dashboard")

conn = get_connection()
cursor = conn.cursor()

# Fetch pending unknown cases
cursor.execute("""
    SELECT id, mobile, image_path, confidence
    FROM unknown_cases
    WHERE status = 'Pending'
""")

cases = cursor.fetchall()

if not cases:
    st.success("No pending cases for review.")
else:
    for case in cases:
        case_id, mobile, image_path, confidence = case

        st.subheader(f"Case ID: {case_id}")
        st.write(f"Farmer Mobile: {mobile}")
        st.write(f"Confidence: {confidence:.2f}")

        image = Image.open(image_path)
        st.image(image, width=300)

        disease = st.text_input(f"Disease Name (Case {case_id})")
        remedy = st.text_area(f"Remedy (Case {case_id})")

        if st.button(f"Submit Diagnosis for Case {case_id}", key=f"submit_{case_id}"):
            cursor.execute("""
                INSERT INTO predictions (mobile, disease, confidence, remedy)
                VALUES (?, ?, ?, ?)
            """, (mobile, disease, confidence, remedy))

            cursor.execute("""
                UPDATE unknown_cases
                SET status = 'Verified'
                WHERE id = ?
            """, (case_id,))

            conn.commit()

            # 📩 SMS
            sms_message = (
                f"Lab Result:\n"
                f"Disease: {disease}\n"
                f"Remedy: {remedy[:120]}"
            )
            sms_service.send_sms(mobile, sms_message)

            st.success("✅ Database updated, SMS sent to farmer")
conn.close()
