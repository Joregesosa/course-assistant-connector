"""
Services package for Course Assistant API.

This package contains service layer modules for business logic,
external API integration, and Redis caching.
"""

from .course_service import CourseService
from .redis_cache_service import StudentCache
from .api_service import get_courses_from_api, clean_html, format_date

__all__ = [
    "CourseService",
    "StudentCache",
    "get_courses_from_api",
    "clean_html",
    "format_date"
]
