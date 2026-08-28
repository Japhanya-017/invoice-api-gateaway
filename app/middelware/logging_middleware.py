import time

from fastapi import Request

from app.utils.loggers import get_logger


logger = get_logger("api-gateway")


async def logging_middleware(
    request: Request,
    call_next
):

    start_time = time.perf_counter()

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    logger.info(
        "Request started | method=%s | path=%s | client=%s",
        request.method,
        request.url.path,
        client_ip
    )

    try:

        response = await call_next(request)

        duration = (
            time.perf_counter() - start_time
        )

        logger.info(
            "Request completed | method=%s | path=%s | "
            "status=%s | duration=%.3fs",
            request.method,
            request.url.path,
            response.status_code,
            duration
        )

        return response

    except Exception:

        duration = (
            time.perf_counter() - start_time
        )

        logger.exception(
            "Request failed | method=%s | path=%s | "
            "duration=%.3fs",
            request.method,
            request.url.path,
            duration
        )

        raise