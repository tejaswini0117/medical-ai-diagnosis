import base64
from io import BytesIO

import cv2
import numpy as np
from PIL import Image

from backend import config


def preprocess_image(file_bytes: bytes) -> tuple:
    """
    Convert uploaded image bytes into a model-ready tensor.

    Returns:
        (img_array, pil_img)
        img_array -> (1, 224, 224, 3)
        pil_img   -> PIL Image
    """
    pil_img = Image.open(BytesIO(file_bytes)).convert("RGB")
    pil_img = pil_img.resize(config.IMAGE_SIZE, Image.LANCZOS)

    img_array = np.array(pil_img, dtype=np.float32)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    return img_array, pil_img


def image_to_base64(pil_img) -> str:
    """
    Convert PIL image to base64 data URI.
    """
    buffer = BytesIO()
    pil_img.save(buffer, format="PNG")
    buffer.seek(0)

    encoded = base64.b64encode(buffer.read()).decode("utf-8")

    return f"data:image/png;base64,{encoded}"


def generate_gradcam(model, img_array, class_idx, pil_img) -> str:
    """
    Generate Grad-CAM visualization.

    Returns:
        Base64 encoded PNG image.
    """
    try:
        import tensorflow as tf

        last_conv_layer = None

        for layer in reversed(model.layers):
            try:
                if len(layer.output_shape) == 4:
                    last_conv_layer = layer
                    break
            except Exception:
                continue

        if last_conv_layer is None:
            return image_to_base64(pil_img)

        grad_model = tf.keras.models.Model(
            inputs=model.inputs,
            outputs=[
                last_conv_layer.output,
                model.output
            ]
        )

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)

            class_channel = predictions[:, class_idx]

        gradients = tape.gradient(
            class_channel,
            conv_outputs
        )

        pooled_gradients = tf.reduce_mean(
            gradients,
            axis=(0, 1, 2)
        )

        conv_outputs = conv_outputs[0]

        cam = tf.reduce_sum(
            tf.multiply(pooled_gradients, conv_outputs),
            axis=-1
        )

        cam = tf.maximum(cam, 0)

        max_value = tf.reduce_max(cam)

        if float(max_value) > 0:
            cam = cam / max_value

        cam = cam.numpy()

        cam = cv2.resize(
            cam,
            config.IMAGE_SIZE
        )

        heatmap = np.uint8(255 * cam)

        heatmap = cv2.applyColorMap(
            heatmap,
            cv2.COLORMAP_JET
        )

        heatmap = cv2.cvtColor(
            heatmap,
            cv2.COLOR_BGR2RGB
        )

        original = np.array(
            pil_img.resize(config.IMAGE_SIZE)
        )

        overlay = (
            0.55 * original +
            0.45 * heatmap
        )

        overlay = np.clip(
            overlay,
            0,
            255
        ).astype(np.uint8)

        overlay_img = Image.fromarray(overlay)

        return image_to_base64(overlay_img)

    except Exception:
        return image_to_base64(pil_img)