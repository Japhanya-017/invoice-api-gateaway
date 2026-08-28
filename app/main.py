from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.middelware.cors import configure_cors
from app.middelware.logging_middleware import logging_middleware


from app.routers.gateway_router import router as gateway_router

from app.utils.loggers import get_logger


logger = get_logger("api-gateway")


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info(
        "API Gateway starting..."
    )

    yield

    logger.info(
        "API Gateway shutting down..."
    )


app = FastAPI(
    title="Invoice API Gateway",
    version="1.0.0",
    lifespan=lifespan
)


configure_cors(app)

app.middleware("http")(
    logging_middleware
)


app.include_router(
    gateway_router
)


@app.get("/health")
async def health():

    return {
        "status": "UP",
        "service": "api-gateway"
    }