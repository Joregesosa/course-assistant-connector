"""
Models package for Course Assistant API.

This package contains all Pydantic models used for request/response validation
and data serialization throughout the application.
"""

from .schemas import (
    CourseRequest,
    Assignment,
    Course,
    CoursesResponse,
    ErrorResponse,
    HealthResponse
)

__all__ = [
    "CourseRequest",
    "Assignment",
    "Course",
    "CoursesResponse",
    "ErrorResponse",
    "HealthResponse"
]
