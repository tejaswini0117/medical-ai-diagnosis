from tensorflow.keras.models import load_model

model = load_model("backend/model/xray_model.h5")

def get_model():
    return model