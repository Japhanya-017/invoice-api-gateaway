from fastapi import APIRouter, HTTPException, Request, Response, status

from app.core.config import settings
from app.core.security import decode_access_token
from app.services.routing_service import forward_request


router = APIRouter(
    prefix="/api",
    tags=["Gateway"],
)


# ============================================================
# Microservice Registry
# ============================================================

SERVICES = {
    "auth": settings.LOGIN_SERVICE_URL,
    "employees": settings.EMPLOYEE_SERVICE_URL,
    "clients": settings.EMPLOYEE_SERVICE_URL,
    "invoices": settings.INVOICE_SERVICE_URL,
    "billing": settings.BILLING_SERVICE_URL,
}


# ============================================================
# Public Routes
# ============================================================

PUBLIC_ROUTES = {
    "auth/register",
    "auth/login",
    "auth/login/request-otp",
    "auth/login/verify-otp",
    "auth/verify-otp",
}


# ============================================================
# Create Gateway Response
# ============================================================

def create_response(response) -> Response:

    excluded_headers = {
        "content-encoding",
        "transfer-encoding",
        "connection",
    }

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers={
            key: value
            for key, value in response.headers.items()
            if key.lower() not in excluded_headers
        },
        media_type=response.headers.get("content-type"),
    )


# ============================================================
# Gateway Route
# ============================================================

@router.api_route(
    "/{service}/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
)
async def gateway(
    service: str,
    request: Request,
    path: str = "",
):

    # --------------------------------------------------------
    # Normalize
    # --------------------------------------------------------

    service = service.strip().lower()
    path = path.strip("/")

    print("========================================")
    print("[API-GATEWAY] REQUEST RECEIVED")
    print("METHOD :", request.method)
    print("SERVICE:", service)
    print("PATH   :", path)
    print("URL    :", request.url)
    print("========================================")

    # --------------------------------------------------------
    # Find service
    # --------------------------------------------------------

    service_url = SERVICES.get(service)

    if not service_url:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Requested service '{service}' was not found.",
        )

    # --------------------------------------------------------
    # Build route identifier
    # --------------------------------------------------------

    route = f"{service}/{path}" if path else service

    # --------------------------------------------------------
    # JWT validation
    # --------------------------------------------------------

    if route not in PUBLIC_ROUTES:

        authorization = request.headers.get("Authorization")

        if not authorization:

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header is missing.",
            )

        try:

            scheme, token = authorization.split(" ", 1)

            if scheme.lower() != "bearer":
                raise ValueError

            decode_access_token(token)

        except (ValueError, HTTPException):

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired authentication token.",
            )

    # ========================================================
    # IMPORTANT PART
    # ========================================================
    #
    # Gateway:
    #
    #   /api/employees/
    #
    # must become:
    #
    #   http://localhost:8002/employees/
    #
    # NOT:
    #
    #   http://localhost:8002/api/employees/
    #
    # ========================================================

    if path:

        target_path = f"{service}/{path}"

    else:

        # target_path = f"{service}/"
        target_path = service

    url = (
        f"{service_url.rstrip('/')}/"
        f"{target_path.lstrip('/')}"
    )

    # --------------------------------------------------------
    # Logging
    # --------------------------------------------------------

    print("========================================")
    print("[API-GATEWAY] FORWARDING REQUEST")
    print("METHOD :", request.method)
    print("FROM   :", request.url)
    print("TO     :", url)
    print("========================================")

    # --------------------------------------------------------
    # Prepare headers
    # --------------------------------------------------------

    headers = dict(request.headers)

    headers.pop("host", None)

    # --------------------------------------------------------
    # Forward request
    # --------------------------------------------------------

    response = await forward_request(
        method=request.method,
        url=url,
        headers=headers,
        body=await request.body(),
        query_params=dict(request.query_params),
    )

    # --------------------------------------------------------
    # Log response
    # --------------------------------------------------------

    print("========================================")
    print("[API-GATEWAY] RESPONSE")
    print("STATUS:", response.status_code)
    print("URL   :", url)
    print("========================================")

    # --------------------------------------------------------
    # Return exact employee-service response
    # --------------------------------------------------------

    return create_response(response)