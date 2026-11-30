
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.schemas import (
    PredictionRequest,
    PredictionResult,
    InvalidInputError,
    ModelInferenceError
)
from app.service import QualityInspectionService
from app.logger import get_json_logger


logger = get_json_logger("visual_inspector")
inspection_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global inspection_service

    inspection_service = QualityInspectionService()
    logger.info("Service started")

    yield

    inspection_service = None
    logger.info("Service stopped")


app = FastAPI(
    title="Visual Quality Inspection API",
    version="1.0.0",
    description="API для визуального контроля качества продукции",
    lifespan=lifespan
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_version": inspection_service.model.model_version
    }


@app.post("/predict", response_model=PredictionResult)
def predict(req: PredictionRequest):
    try:
        result = inspection_service.process(req)

        logger.info(
            "prediction",
            extra={
                "extra_data": {
                    "trace_id": result.trace_id,
                    "request_id": result.request_id,
                    "item_id": result.item_id,
                    "prediction": result.prediction.value,
                    "confidence": result.confidence,
                    "source": result.source
                }
            }
        )

        return result

    except InvalidInputError as e:
        logger.warning(
            "invalid_input",
            extra={
                "extra_data": {
                    "item_id": req.item_id
                }
            }
        )
        raise HTTPException(status_code=422, detail=str(e))

    except ModelInferenceError as e:
        logger.error("model_inference_error")
        raise HTTPException(status_code=500, detail=str(e))

    except Exception as e:
        logger.error(
            "internal_error",
            extra={"extra_data": {"error": str(e)}}
        )
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера"
        )
