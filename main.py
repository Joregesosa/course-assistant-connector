"""
FastAPI application for Course Assistant API.

This module defines the main FastAPI application with routes for retrieving
user course data with Redis caching capabilities.
"""

import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Body, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from models.schemas import (
    CourseRequest,
    CoursesResponse,
    ErrorResponse,
    HealthResponse,
    Course,
    Assignment
)
from services.course_service import CourseService

# Configure logging
settings = get_settings()
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifespan events.
    
    This context manager handles startup and shutdown logic,
    including configuration validation and resource cleanup.
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    if not settings.validate():
        logger.error("Configuration validation failed!")
        raise RuntimeError("Invalid configuration - check environment variables")
    
    logger.info("Configuration validated successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Initialize FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "API for retrieving user course data with Redis caching. "
        "Provides efficient access to course information including assignments, "
        "grades, and submission status."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize course service
course_service = CourseService(cache_expiration=settings.REDIS_CACHE_EXPIRATION)


@app.get(
    "/",
    summary="Root endpoint",
    description="Returns basic API information"
)
async def root():
    """
    Root endpoint providing API information.
    
    Returns:
        Dictionary with API name and version.
    """
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check endpoint",
    description="Check the health status of the API and its dependencies"
)
async def health_check():
    """
    Perform a health check on the API and its dependencies.
    
    This endpoint checks:
    - Application status
    - Redis connectivity
    
    Returns:
        HealthResponse with status information.
    """
    redis_connected = False
    
    try:
        # Test Redis connection
        if course_service.cache.redis_client:
            course_service.cache.redis_client.ping()
            redis_connected = True
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
    
    status_value = "healthy" if redis_connected else "degraded"
    message = "All systems operational" if redis_connected else "Redis connection unavailable"
    
    return HealthResponse(
        status=status_value,
        redis_connected=redis_connected,
        message=message
    )


@app.post(
    "/api/v1/courses",
    response_model=CoursesResponse,
    responses={
        200: {"description": "Successfully retrieved course data"},
        400: {"model": ErrorResponse, "description": "Invalid user_id"},
        404: {"model": ErrorResponse, "description": "User not found or no courses available"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    },
    summary="Get user courses",
    description=(
        "Retrieve course data for a specific user. "
        "Data is first checked in Redis cache. If not found, it's fetched from "
        "the external API and cached for subsequent requests."
    )
)
async def get_user_courses(
    request: CourseRequest = Body(
        ...,
        description="Request body containing user_id"
    )
):
    """
    Get course data for a specific user.
    
    Args:
        request: CourseRequest object containing user_id.
        
    Returns:
        CoursesResponse with course data and metadata.
        
    Raises:
        HTTPException: If user_id is invalid or data retrieval fails.
    """
    try:
        user_id = request.user_id.strip()
        
        # Validate user_id
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="user_id cannot be empty"
            )
        
        # Get course data
        courses = course_service.get_user_courses(user_id)
        
    
        logger.info(
            f"Successfully retrieved {len(courses)} courses for user {user_id}"
        )
        
        return CoursesResponse(
            user_id=user_id,
            courses=courses,
            total_courses=len(courses)
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error retrieving courses: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve course data: {str(e)}"
        )


# Custom exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """
    Custom HTTP exception handler.
    
    Provides consistent error response format across the API.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "message": exc.detail,
            "user_id": request.path_params.get("user_id")
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
