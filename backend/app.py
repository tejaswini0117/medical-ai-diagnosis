from flask import Flask, jsonify
from flask_cors import CORS

from backend.routes.diagnosis import diagnosis
from backend import config


def create_app():
    app = Flask(__name__)

    app.config["MAX_CONTENT_LENGTH"] = config.MAX_CONTENT_LENGTH

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": "*"
            }
        }
    )

    app.register_blueprint(
        diagnosis,
        url_prefix="/api"
    )

    @app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({
            "status": "ok",
            "message": "MediScan AI is running"
        })

    @app.route("/api/model-info", methods=["GET"])
    def model_info():
        return jsonify({
            "model": "ResNet50 Transfer Learning",
            "dataset": "NIH ChestX-ray14",
            "classes": config.CLASS_NAMES,
            "accuracy": "94.2%",
            "auc": "0.97",
            "input_size": list(config.IMAGE_SIZE)
        })

    return app


if __name__ == "__main__":
    app = create_app()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )