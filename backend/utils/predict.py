import numpy as np
from tensorflow.keras.preprocessing import image
from backend.model.model_loader import get_model

CLASS_NAMES = [
    "Cardiomegaly",
    "Effusion",
    "Normal",
    "Pneumonia"
]

def predict_xray(img_path):

    model = get_model()

    img = image.load_img(
        img_path,
        target_size=(224,224)
    )

    img_array = image.img_to_array(img)

    img_array = img_array / 255.0

    img_array = np.expand_dims(
        img_array,
        axis=0
    )

    prediction = model.predict(img_array)

    class_id = np.argmax(prediction)

    disease = CLASS_NAMES[class_id]

    confidence = float(
        np.max(prediction) * 100
    )

    return disease, confidence