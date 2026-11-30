
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.schemas import (
    PredictionResult,
    PredictionLabel,
    InvalidInputError
)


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


def test_health():
    with patch("app.main.QualityInspectionService", FakeService):
        with TestClient(app) as client:
            response = client.get("/health")

            assert response.status_code == 200
            assert response.json()["status"] == "ok"


def test_predict_success():
    with patch("app.main.QualityInspectionService", FakeService):
        with TestClient(app) as client:
            response = client.post("/predict", json={
                "item_id": "ITEM_001",
                "image_base64": "valid-test-image",
                "camera_id": "CAM_1"
            })

            assert response.status_code == 200
            assert response.json()["source"] == "model"
            assert response.json()["trace_id"] == "test-trace"


def test_predict_invalid_image():
    with patch("app.main.QualityInspectionService", FakeService):
        with TestClient(app) as client:
            response = client.post("/predict", json={
                "item_id": "ITEM_002",
                "image_base64": "invalid-base64",
                "camera_id": "CAM_1"
            })

            assert response.status_code == 422
