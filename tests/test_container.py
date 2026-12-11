
import os
import requests

BASE_URL = "http://localhost:8000"
TOKEN = os.getenv("APP_DEMO_TOKEN", "local-test-only")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}


def test_health():
    """Проверка доступности сервиса"""
    res = requests.get(f"{BASE_URL}/health")

    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_readiness():
    """Проверка готовности модели"""
    res = requests.get(f"{BASE_URL}/ready")

    assert res.status_code == 200
    assert res.json()["status"] == "ready"
    assert res.json()["model_version"] == "1.0.0"


def test_predict_invalid_data():
    """Проверка валидации входных данных"""
    payload = {
        "item_id": "",
        "image_base64": "invalid_base64_string",
        "camera_id": "cam_01"
    }

    res = requests.post(
        f"{BASE_URL}/api/v1/predict",
        headers=HEADERS,
        json=payload
    )

    assert res.status_code == 422


def test_predict_valid_request():
    """Проверка успешного предсказания"""
    base64_image = (
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ"
        "AAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )

    payload = {
        "item_id": "item_123",
        "image_base64": base64_image,
        "camera_id": "cam_01"
    }

    res = requests.post(
        f"{BASE_URL}/api/v1/predict",
        headers=HEADERS,
        json=payload
    )

    assert res.status_code == 200

    data = res.json()

    assert "request_id" in data
    assert "trace_id" in data
    assert "prediction" in data
    assert data["prediction"] in ["DEFECT", "NORMAL"]
    assert 0.0 <= data["confidence"] <= 1.0
