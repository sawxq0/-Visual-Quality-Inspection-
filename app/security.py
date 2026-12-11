
import os
import secrets
from dataclasses import dataclass

from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Client:
    client_id: str
    can_predict: bool = True


def verify_token(
    credentials: HTTPAuthorizationCredentials | None = Security(bearer)
) -> Client:
    expected = os.getenv("APP_DEMO_TOKEN")

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Учетные данные сервиса не настроены"
        )

    token = credentials.credentials if credentials else ""

    if not token or not secrets.compare_digest(token, expected):
        raise HTTPException(
            status_code=401,
            detail="Недействительные учетные данные",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return Client(client_id="inspection_client")


def require_predict(
    client: Client = Security(verify_token)
) -> Client:
    if not client.can_predict:
        raise HTTPException(
            status_code=403,
            detail="Действие запрещено"
        )

    return client
