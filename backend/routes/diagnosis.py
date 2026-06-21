import io
import uuid
import traceback
import logging

from flask import (
    Blueprint,
    jsonify,
    request,
    send_file
)

from backend import config
from backend.utils.model_loader import get_model
from backend.utils.image_processor import (
    preprocess_image,
    generate_gradcam
)
from backend.utils.report_generator import generate_report_text
from backend.utils.pdf_generator import generate_pdf_report

logger = logging.getLogger(__name__)

diagnosis = Blueprint("diagnosis", __name__)


def allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()
    return extension in config.ALLOWED_EXTENSIONS


@diagnosis.route("/diagnose", methods=["POST"])
def diagnose():
    try:
        if "image" not in request.files:
            return jsonify({
                "success": False,
                "message": "No image file provided."
            }), 400

        file = request.files["image"]

        if file.filename == "":
            return jsonify({
                "success": False,
                "message": "No file selected."
            }), 400

        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "message": "Invalid file type. Allowed: JPG, JPEG, PNG, DCM."
            }), 400

        file_bytes = file.read()

        if len(file_bytes) > config.MAX_CONTENT_LENGTH:
            return jsonify({
                "success": False,
                "message": "File exceeds maximum size of 10 MB."
            }), 413

        model = get_model()

        img_array, pil_img = preprocess_image(file_bytes)

        predictions = model.predict(img_array, verbose=0)[0]

        predicted_index = int(predictions.argmax())

        predicted_class = config.CLASS_NAMES[predicted_index]

        confidence = round(
            float(predictions[predicted_index]) * 100,
            2
        )

        all_probabilities = {
            class_name: round(float(prob) * 100, 2)
            for class_name, prob in zip(
                config.CLASS_NAMES,
                predictions
            )
        }

        gradcam_image = generate_gradcam(
            model,
            img_array,
            predicted_index,
            pil_img
        )

        report_text = generate_report_text(
            predicted_class,
            confidence
        )

        report_id = str(uuid.uuid4())[:8].upper()

        return jsonify({
            "success": True,
            "report_id": report_id,
            "prediction": predicted_class,
            "confidence": confidence,
            "all_probabilities": all_probabilities,
            "gradcam_image": gradcam_image,
            "report_text": report_text,
            "disclaimer": config.DISCLAIMER
        })

    except Exception as e:
        logger.error(traceback.format_exc())

        return jsonify({
            "success": False,
            "message": str(e),
            "error": "Internal server error"
        }), 500


@diagnosis.route("/generate-report", methods=["POST"])
def generate_report():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "message": "No report data provided."
            }), 400

        pdf_bytes = generate_pdf_report(data)

        report_id = data.get("report_id", "UNKNOWN")

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"MediScan_Report_{report_id}.pdf"
        )

    except Exception as e:
        logger.error(traceback.format_exc())

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500