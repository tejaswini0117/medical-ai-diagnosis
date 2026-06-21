# Run with: pytest tests/test_api.py -v  (backend must be running)

import os
import pytest
import requests

BASE_URL = "http://localhost:5000/api"

CLASS_NAMES = [
    "Normal",
    "Pneumonia",
    "Cardiomegaly",
    "Effusion"
]


def test_health_check():
    response = requests.get(f"{BASE_URL}/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert "message" in data


def test_model_info():
    response = requests.get(f"{BASE_URL}/model-info")

    assert response.status_code == 200

    data = response.json()

    assert "classes" in data
    assert isinstance(data["classes"], list)
    assert len(data["classes"]) == 4


def test_no_file_returns_400():
    response = requests.post(
        f"{BASE_URL}/diagnose"
    )

    assert response.status_code == 400

    data = response.json()

    assert data["success"] is False


def test_invalid_file_type_returns_400():
    files = {
        "image": (
            "sample.pdf",
            b"fake pdf content",
            "application/pdf"
        )
    }

    response = requests.post(
        f"{BASE_URL}/diagnose",
        files=files
    )

    assert response.status_code == 400

    data = response.json()

    assert data["success"] is False


def test_large_file_rejected():
    large_content = b"a" * (
        10 * 1024 * 1024 + 1
    )

    files = {
        "image": (
            "large.jpg",
            large_content,
            "image/jpeg"
        )
    }

    response = requests.post(
        f"{BASE_URL}/diagnose",
        files=files
    )

    assert response.status_code == 413

    data = response.json()

    assert data["success"] is False


@pytest.mark.skipif(
    not os.path.exists("sample_xray.jpg"),
    reason="sample_xray.jpg not found"
)
def test_valid_diagnosis():
    with open(
        "sample_xray.jpg",
        "rb"
    ) as img:

        files = {
            "image": (
                "sample_xray.jpg",
                img,
                "image/jpeg"
            )
        }

        response = requests.post(
            f"{BASE_URL}/diagnose",
            files=files
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True

    assert (
        data["prediction"]
        in CLASS_NAMES
    )

    assert (
        0 <= data["confidence"] <= 100
    )

    assert (
        len(
            data["all_probabilities"]
        ) == 4
    )

    assert data[
        "gradcam_image"
    ].startswith("data:image")


@pytest.mark.skipif(
    not os.path.exists("sample_xray.jpg"),
    reason="sample_xray.jpg not found"
)
def test_probabilities_sum_near_100():
    with open(
        "sample_xray.jpg",
        "rb"
    ) as img:

        files = {
            "image": (
                "sample_xray.jpg",
                img,
                "image/jpeg"
            )
        }

        response = requests.post(
            f"{BASE_URL}/diagnose",
            files=files
        )

    assert response.status_code == 200

    data = response.json()

    total = sum(
        data["all_probabilities"].values()
    )

    assert abs(total - 100) <= 1.0