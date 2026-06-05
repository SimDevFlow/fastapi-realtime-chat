from pydantic import BaseModel


class ErrorResponse(BaseModel):
    detail: str

class ApiResponses:
    BAD_REQUEST = {
        "model": ErrorResponse,
        "description": "Bad Request",
    }

    UNAUTHORIZED = {
        "model": ErrorResponse,
        "description": "Unauthorized",
    }

    INTERNAL_ERROR = {
        "model": ErrorResponse,
        "description": "Internal Server Error",
    }

    COMMON = {
        400: BAD_REQUEST,
        401: UNAUTHORIZED,
        500: INTERNAL_ERROR,
    }