from tensorflow.keras.models import load_model

model = load_model("backend/model/xray_model.h5")

print("Model loaded successfully!")
print("Input Shape:", model.input_shape)
print("Output Shape:", model.output_shape)