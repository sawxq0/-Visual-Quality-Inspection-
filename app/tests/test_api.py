
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.schemas import (
    PredictionResult,
    PredictionLabel,
    InvalidInputError
)


TEST_TOKEN = "local-test-only"

HEADERS = {
    "Authorization": f"Bearer {TEST_TOKEN}"
}


class FakeService:
    def __init__(self):
        self.model = type("Model", (), {"model_version": "1.0.0"})()

    def process(self, request):
        if request.image_base64 == "invalid-base64":
            raise InvalidInputError("Некорректное изображение")

        return PredictionResult(
            request_id="test-request",
            trace_id="test-trace",
            item_id=request.item_id,
            prediction=PredictionLabel.NORMAL,
            confidence=0.95,
            model_version="1.0.0",
            manual_review_required=False,
            defect_mask_url=None,
            source="model"
        )


@pytest.fixture
def client():
    with patch("app.main.QualityInspectionService", FakeService):
        with patch.dict("os.environ", {"APP_DEMO_TOKEN": TEST_TOKEN}):
            with TestClient(app) as test_client:
                yield test_client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["model_version"] == "1.0.0"


def test_predict_success(client):
    response = client.post(
        "/api/v1/predict",
        headers=HEADERS,
        json={
            "item_id": "ITEM_001",
            "image_base64": "valid-test-image",
            "camera_id": "CAM_1"
        }
    )

    assert response.status_code == 200
    assert response.json()["source"] == "model"
    assert response.json()["trace_id"] == "test-trace"


def test_predict_invalid_image(client):
    response = client.post(
        "/api/v1/predict",
        headers=HEADERS,
        json={
            "item_id": "ITEM_002",
            "image_base64": "invalid-base64",
            "camera_id": "CAM_1"
        }
    )

    assert response.status_code == 422


def test_predict_without_token(client):
    response = client.post(
        "/api/v1/predict",
        json={
            "item_id": "ITEM_003",
            "image_base64": "valid-test-image",
            "camera_id": "CAM_1"
        }
    )

    assert response.status_code == 401


def test_predict_invalid_token(client):
    response = client.post(
        "/api/v1/predict",
        headers={"Authorization": "Bearer wrong-token"},
        json={
            "item_id": "ITEM_004",
            "image_base64": "valid-test-image",
            "camera_id": "CAM_1"
        }
    )

    assert response.status_code == 401
