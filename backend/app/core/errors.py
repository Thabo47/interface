from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    del request
    code = exc.detail if isinstance(exc.detail, str) else "request_error"
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": code, "message": exc.detail},
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    del request, exc
    return JSONResponse(
        status_code=422,
        content={
            "code": "validation_error",
            "message": "The request contains invalid fields.",
        },
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    del request, exc
    return JSONResponse(
        status_code=500,
        content={
            "code": "internal_error",
            "message": "An unexpected server error occurred.",
        },
    )


def unauthorized(message: str = "Authentication is required.") -> HTTPException:
    return HTTPException(status_code=401, detail=message)


def forbidden(message: str = "Access is not permitted.") -> HTTPException:
    return HTTPException(status_code=403, detail=message)

