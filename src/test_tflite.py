import tensorflow as tf
import numpy as np
from PIL import Image
import os
from labels import LABELS
import json


TFLITE_PATH = os.path.join("models", "crop_disease_model.tflite")
IMAGE_PATH = r"C:\Users\thimm\PycharmProjects\PythonProject2\Data\samples\sample_leaf.jpg"

IMG_SIZE = (224, 224)
INPUT_DTYPE = np.float32

def load_image(path, target_size):
    img = Image.open(path).convert("RGB")
    img = img.resize(target_size)
    arr = np.array(img, dtype=np.float32) / 255.0
    arr = np.expand_dims(arr, axis=0)
    return arr

def main():

    interpreter = tf.lite.Interpreter(model_path=TFLITE_PATH)
    interpreter.allocate_tensors()


    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()


    input_data = load_image(IMAGE_PATH, IMG_SIZE).astype(INPUT_DTYPE)


    interpreter.set_tensor(input_details[0]['index'], input_data)


    interpreter.invoke()


    output_data = interpreter.get_tensor(output_details[0]['index'])
    probs = output_data[0]
    pred_idx = int(np.argmax(probs))
    pred_label = LABELS[pred_idx]
    confidence = float(np.max(probs))

    print(f"Predicted class: {pred_label}")
    print(f"Confidence: {confidence:.4f}")
    remedies_path = r"C:\Users\thimm\PycharmProjects\PythonProject2\src\remedies.json"
    with open(remedies_path, "r") as f:
        remedies = json.load(f)


    advice = remedies.get(pred_label, "No remedy found. Please consult an agronomist.")
    print("Remedy:", advice)


if __name__ == "__main__":
    main()