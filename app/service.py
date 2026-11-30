
import uuid
import base64
import io

import numpy as np
from PIL import Image

from app.schemas import PredictionRequest, PredictionResult, PredictionLabel
from app.preprocessing import prepare_image
from app.inference import DefectClassifier, ModelInferenceError


class QualityInspectionService:
    def __init__(self):
        self.model = DefectClassifier(model_version="1.0.0")
        self.confidence_threshold = 0.75

    def process(self, request: PredictionRequest) -> PredictionResult:
        tensor = prepare_image(request.image_base64)

        request_id = str(uuid.uuid4())

        try:
            label_str, confidence = self.model.predict(tensor)
            label = PredictionLabel(label_str)
            source = "model"
            manual_review = confidence < self.confidence_threshold

        except ModelInferenceError:
            image_data = base64.b64decode(request.image_base64)
            image = Image.open(io.BytesIO(image_data)).convert("L")

            contrast = np.std(np.array(image))

            if contrast < 40:
                label = PredictionLabel.DEFECT
            else:
                label = PredictionLabel.NORMAL

            confidence = 0.5
            source = "fallback_rule"
            manual_review = True

        return PredictionResult(
            request_id=request_id,
            trace_id=request_id,
            item_id=request.item_id,
            prediction=label,
            confidence=confidence,
            model_version=self.model.model_version,
            manual_review_required=manual_review,
            defect_mask_url=None,
            source=source
        )
