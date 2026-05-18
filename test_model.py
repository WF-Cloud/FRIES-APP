from ultralytics import YOLO
import cv2
from collections import Counter
import sys
import os

# 1. Load your trained AI model
model = YOLO("best.pt")

# 2. Check if user provided an argument in the command line
if len(sys.argv) < 2:
    print("\n" + "="*50)
    print("                 HOW TO RUN THIS APP")
    print("="*50)
    print(" Option A (Scan a Picture):")
    print("   python test_model.py istockphoto-589985234-612x612.jpg")
    print("\n Option B (Scan Live via Camera):")
    print("   python test_model.py camera")
    print("="*50 + "\n")
    sys.exit(1)

source_input = sys.argv[1]

# ----------------------------------------------------
# MODE 1: LIVE WEBCAM SCANNING
# ----------------------------------------------------
if source_input.lower() == "camera":
    print("\n[!] Opening webcam... Press 'q' to freeze frame and analyze.")
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[!] Error: Could not open your webcam.")
        sys.exit(1)

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[!] Error: Failed to grab frame.")
            break

        # Live real-time visualization loop
        results = model(frame, stream=True)
        for r in results:
            annotated_frame = r.plot()

        cv2.imshow("Live Ingredient Scanner (Press 'q' to Scan)", annotated_frame)

        # Press 'q' to break the stream loop and lock onto the current image matrix
        if cv2.waitKey(1) & 0xFF == ord('q'):
            final_scanned_frame = frame.copy()
            break

    cap.release()
    cv2.destroyAllWindows()
    
    # Send the captured layout into the engine
    final_results = model(final_scanned_frame)

# ----------------------------------------------------
# MODE 2: STATIC PICTURE FILE SCANNING
# ----------------------------------------------------
else:
    if not os.path.exists(source_input):
        print(f"\n[!] ERROR: The file '{source_input}' was not found in this folder.\n")
        sys.exit(1)
        
    final_results = model(source_input)

# ----------------------------------------------------
# FINAL PHASE: TRANSLATION & DATABASE DATA PREPARATION
# ----------------------------------------------------

# Middleman translation dictionary to align AI English labels with your Database
INGREDIENT_TRANSLATION_MAP = {
    "tomato": "rukh tamator",
    "onion": "pyaz",
    "garlic": "lahsun",
    "potato": "aalu",
    "egg": "anda"
    # Keep appending your mismatched DB strings here!
}

database_compatible_ingredients = []

for box in final_results[0].boxes:
    class_id = int(box.cls[0])
    label = model.names[class_id].lower()
    
    # Apply local database translations if needed
    if label in INGREDIENT_TRANSLATION_MAP:
        db_name = INGREDIENT_TRANSLATION_MAP[label]
        database_compatible_ingredients.append(db_name)
    else:
        database_compatible_ingredients.append(label)

# Aggregate counts using the database compatible tags
ingredient_counts = Counter(database_compatible_ingredients)

# Clear summary console report
print("\n" + "="*45)
print("     FINAL PROCESSED DATABASE INGREDIENTS     ")
print("="*45)
if ingredient_counts:
    for ingredient, count in ingredient_counts.items():
        print(f" -> DB Keyword [{ingredient}]: {count} found")
else:
    print("No ingredients found.")
print("="*45)

# Array format that you will inject directly into your SQL queries later
print("\nClean Array for Backend Logic Processing:")
print(list(set(database_compatible_ingredients)))
print("="*45 + "\n")

# Show frozen output verification image frame on screen
final_annotated_img = final_results[0].plot()
cv2.namedWindow("Scan Results", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Scan Results", 800, 600)
cv2.imshow("Scan Results", final_annotated_img)

print("Press any key on this image window to close.")
cv2.waitKey(0)
cv2.destroyAllWindows()