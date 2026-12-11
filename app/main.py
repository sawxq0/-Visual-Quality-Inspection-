
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Security

from app.schemas import (
    PredictionRequest,
    PredictionResult,
    InvalidInputError,
    ModelInferenceError
)
from app.service import QualityInspectionService
from app.security import Client, require_predict
from app.limiter import MemoryRateLimiter
from app.logger import get_json_logger


logger = get_json_logger("visual_inspector")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.inspection_service = None
    app.state.limiter = MemoryRateLimiter(
        limit=60,
        window_seconds=60
    )

    try:
        app.state.inspection_service = QualityInspectionService()
        logger.info("Service started")
    except Exception:
        logger.exception("Service initialization failed")

    yield

    app.state.inspection_service = None
    logger.info("Service stopped")


app = FastAPI(
    title="Visual Quality Inspection API",
    version="2.0.0",
    description="API для визуального контроля качества продукции",
    lifespan=lifespan
)


def get_service():
    service = app.state.inspection_service

    if service is None:
        raise HTTPException(
            status_code=503,
            detail="Сервис модели временно недоступен"
        )

    return service


def admitted_client(
    client: Client = Security(require_predict)
):
    app.state.limiter.check(client.client_id)
    return client


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def readiness():
    service = app.state.inspection_service

    if service is None:
        raise HTTPException(
            status_code=503,
            detail="Модель не готова к обработке запросов"
        )

    return {
        "status": "ready",
        "model_version": service.model.model_version
    }


@app.post(
    "/api/v1/predict",
    response_model=PredictionResult
)
def predict(
    req: PredictionRequest,
    client: Client = Depends(admitted_client),
    service: QualityInspectionService = Depends(get_service)
):
    try:
        result = service.process(req)

        logger.info(
            "prediction",
            extra={
                "extra_data": {
                    "trace_id": result.trace_id,
                    "request_id": result.request_id,
                    "item_id": result.item_id,
                    "prediction": result.prediction.value,
                    "source": result.source
                }
            }
        )

        return result

    except InvalidInputError as e:
        raise HTTPException(status_code=422, detail=str(e))

    except ModelInferenceError as e:
        raise HTTPException(status_code=503, detail=str(e))

    except HTTPException:
        raise

    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера"
        )
