import httpx

from app.utils.loggers import get_logger


logger = get_logger(__name__)


async def forward_request(
    method: str,
    url: str,
    headers: dict | None = None,
    body: bytes | None = None,
    query_params: dict | None = None
):

    logger.info(
        "Forwarding request | method=%s | url=%s",
        method,
        url
    )

    async with httpx.AsyncClient() as client:

        response = await client.request(
            method=method,
            url=url,
            headers=headers,
            content=body,
            params=query_params,
            timeout=30.0
        )

    logger.info(
        "Microservice response | status=%s | url=%s",
        response.status_code,
        url
    )

    return response