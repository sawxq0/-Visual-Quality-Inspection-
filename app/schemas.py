
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class PredictionLabel(str, Enum):
    DEFECT = "DEFECT"
    NORMAL = "NORMAL"


class PredictionRequest(BaseModel):
    item_id: str = Field(..., min_length=1, description="Уникальный идентификатор изделия")
    image_base64: str = Field(..., min_length=10, description="Изображение в формате base64")
    camera_id: str = Field(..., min_length=1, description="Идентификатор камеры")


class PredictionResult(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    request_id: str = Field(..., description="Уникальный ID запроса")
    trace_id: str = Field(..., description="Сквозной идентификатор запроса")
    item_id: str
    prediction: PredictionLabel
    confidence: float = Field(..., ge=0.0, le=1.0)
    model_version: str
    manual_review_required: bool
    defect_mask_url: Optional[str] = None
    source: str = Field(..., description="Источник результата: model или fallback_rule")


class InvalidInputError(Exception):
    pass


class ModelInferenceError(Exception):
    pass
