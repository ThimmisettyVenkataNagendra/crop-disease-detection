import tensorflow as tf


h5_model_path = "models/crop_disease_model.h5"


tflite_model_path = "models/crop_disease_model.tflite"


model = tf.keras.models.load_model(h5_model_path)


converter = tf.lite.TFLiteConverter.from_keras_model(model)


converter.optimizations = [tf.lite.Optimize.DEFAULT]


tflite_model = converter.convert()


with open(tflite_model_path, "wb") as f:
    f.write(tflite_model)

print(f"✅ Model successfully converted to {tflite_model_path}")