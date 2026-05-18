import streamlit as st
from ultralytics import YOLO
import cv2
import numpy as np
from collections import Counter

# Set up a clean, modern web page config
st.set_page_config(page_title="AI Ingredient Chef", page_icon="🍳", layout="centered")

# Load your custom AI model weight
@st.cache_resource  # This prevents the model from reloading and slowing down on every click
def load_model():
    return YOLO("best.pt")

model = load_model()

# Database Translation Map
INGREDIENT_TRANSLATION_MAP = {
    "tomato": "rukh tamator",
    "onion": "pyaz",
    "garlic": "lahsun",
    "potato": "aalu",
    "egg": "anda"
}

# --- UI HEADER ---
st.title("🍳 AI Ingredient Scanner & Recipe Matcher")
st.write("Scan your kitchen ingredients using AI to find compatible database recipes instantly.")
st.markdown("---")

# --- UI SIDEBAR / SELECTION ---
st.sidebar.header("⚙️ Input Configuration")
scan_mode = st.sidebar.radio("Choose Input Method:", ["📁 Upload an Image", "📷 Use Live Camera"])

final_image = None

# --- MODE 1: FILE UPLOADER ---
if scan_mode == "📁 Upload an Image":
    uploaded_file = st.file_uploader("Choose an image file...", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        # Convert file stream to OpenCV matrix format safely
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        final_image = cv2.imdecode(file_bytes, 1)

# --- MODE 2: CAMERA CAPTURE ---
else:
    st.info("Click the button below to snap a picture using your webcam.")
    camera_file = st.camera_input("Take a photo of your ingredients")
    if camera_file is not None:
        file_bytes = np.asarray(bytearray(camera_file.read()), dtype=np.uint8)
        final_image = cv2.imdecode(file_bytes, 1)

# --- PROCESSING & VISUALIZATION ---
if final_image is not None:
    st.subheader("🔍 AI Computer Vision Analysis")
    
    # Run YOLO object detection
    with st.spinner("AI is analyzing your ingredients..."):
        results = model(final_image)
    
    # Extract, clean, and map detected outputs
    detected_ingredients = []
    for box in results[0].boxes:
        label = model.names[int(box.cls[0])].lower()
        # Apply translation map
        db_name = INGREDIENT_TRANSLATION_MAP.get(label, label)
        detected_ingredients.append(db_name)
        
    ingredient_counts = Counter(detected_ingredients)
    
    # Render the layout using split visual columns
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("**Processed Output View:**")
        # Plot the bounding boxes image matrix and display it on the web app
        annotated_img = results[0].plot()
        # Convert BGR (OpenCV format) to RGB (Streamlit display format)
        annotated_img_rgb = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB)
        st.image(annotated_img_rgb, use_container_width=True)
        
    with col2:
        st.markdown("**Database Keywords Identified:**")
        if ingredient_counts:
            for item, count in ingredient_counts.items():
                st.success(f"• **{item.capitalize()}** (x{count})")
                
            # Show the raw array data structure that will pass into your SQL database
            st.markdown("---")
            st.markdown("**Structured Backend Array:**")
            st.code(list(set(detected_ingredients)))
        else:
            st.warning("No ingredients detected. Adjust lighting or positioning.")