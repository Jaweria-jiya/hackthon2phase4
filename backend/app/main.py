from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import create_db_and_tables
from app.api.auth import router as auth_router
from app.api.tasks import router as tasks_router
from app.routers.chat import router as chat_router
from app.routers.conversations import router as conversations_router
from app.core.exceptions import (
    OpenAIServiceError,
    DatabaseError,
    ValidationError,
    ConversationNotFoundError,
    RateLimitExceededError,
    TimeoutError
)
from app.schemas.error import ErrorResponse


# Create FastAPI application
app = FastAPI(
    title="Todo Authentication API",
    description="Secure todo application with JWT authentication",
    version="1.0.0"
)


# Configure CORS
origins = settings.CORS_ORIGINS.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handlers
@app.exception_handler(OpenAIServiceError)
async def openai_service_error_handler(request: Request, exc: OpenAIServiceError):
    """Handle OpenAI service errors with user-friendly messages."""
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=ErrorResponse(
            error="OpenAIServiceError",
            detail=exc.message
        ).model_dump()
    )


@app.exception_handler(DatabaseError)
async def database_error_handler(request: Request, exc: DatabaseError):
    """Handle database errors with user-friendly messages."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="DatabaseError",
            detail="A database error occurred. Please try again later."
        ).model_dump()
    )


@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    """Handle validation errors with field-specific messages."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse(
            error="ValidationError",
            detail=exc.message,
            field=exc.field
        ).model_dump()
    )


@app.exception_handler(ConversationNotFoundError)
async def conversation_not_found_handler(request: Request, exc: ConversationNotFoundError):
    """Handle conversation not found errors."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=ErrorResponse(
            error="ConversationNotFoundError",
            detail=exc.message
        ).model_dump()
    )


@app.exception_handler(RateLimitExceededError)
async def rate_limit_error_handler(request: Request, exc: RateLimitExceededError):
    """Handle rate limit errors."""
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content=ErrorResponse(
            error="RateLimitExceededError",
            detail=exc.message
        ).model_dump()
    )


@app.exception_handler(TimeoutError)
async def timeout_error_handler(request: Request, exc: TimeoutError):
    """Handle timeout errors."""
    return JSONResponse(
        status_code=status.HTTP_504_GATEWAY_TIMEOUT,
        content=ErrorResponse(
            error="TimeoutError",
            detail=exc.message
        ).model_dump()
    )


@app.on_event("startup")
async def on_startup():
    """Initialize database tables on startup."""
    await create_db_and_tables()


# Include routers
app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(chat_router)
app.include_router(conversations_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "todo-auth-api",
        "version": "1.0.0"
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Todo Authentication API",
        "docs": "/docs",
        "health": "/health"
    }
