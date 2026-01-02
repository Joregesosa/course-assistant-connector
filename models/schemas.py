"""
Pydantic models for API request/response validation and serialization.

This module defines the data structures used throughout the Course Assistant API,
ensuring type safety and data validation.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class CourseRequest(BaseModel):
    """
    Request model for retrieving user courses.
    
    Attributes:
        user_id: The unique identifier of the user.
        force_refresh: Optional flag to bypass cache and fetch fresh data.
    """
    user_id: str = Field(..., description="User unique identifier", min_length=1, max_length=100)
    force_refresh: Optional[bool] = Field(False, description="Force refresh from API, bypassing cache")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "force_refresh": False
            }
        }


class Assignment(BaseModel):
    """
    Represents an assignment within a course.
    
    Attributes:
        title: The name of the assignment.
        points: Maximum points possible for the assignment.
        due_date: When the assignment is due (formatted string).
        type: The type of submission required.
        instructions: Detailed instructions for the assignment.
        status: Current submission status ("Submitted" or "Pending").
        grade: The score received (only present if submitted and graded).
    """
    title: str = Field(..., description="Assignment title")
    points: float = Field(..., description="Maximum points possible")
    due_date: str = Field(..., description="Due date in simplified format")
    type: str = Field(..., description="Submission type")
    instructions: str = Field(..., description="Assignment instructions")
    status: str = Field(..., description="Submission status: Submitted or Pending")
    grade: Optional[float] = Field(None, description="Grade received if graded")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Final Project",
                "points": 100.0,
                "due_date": "2026-01-15 23:59",
                "type": "online_upload",
                "instructions": "Submit your final project report",
                "status": "Pending",
                "grade": None
            }
        }


class Course(BaseModel):
    """
    Represents a course with its assignments organized by week.
    
    Attributes:
        name: The full name of the course.
        code: The course code/identifier.
        current_week: The current week number of the course.
        assignments_by_week: Dictionary mapping week numbers to lists of assignments.
    """
    name: str = Field(..., description="Course name")
    code: str = Field(..., description="Course code")
    current_week: int = Field(..., description="Current week number")
    assignments_by_week: Dict[str, List[Assignment]] = Field(
        ..., 
        description="Assignments organized by week number"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Introduction to Computer Science",
                "code": "CS101",
                "current_week": 5,
                "assignments_by_week": {
                    "5": [
                        {
                            "title": "Lab 5",
                            "points": 50.0,
                            "due_date": "2026-01-10 23:59",
                            "type": "online_upload",
                            "instructions": "Complete the lab exercises",
                            "status": "Pending"
                        }
                    ]
                }
            }
        }


class CoursesResponse(BaseModel):
    """
    Response model for course data retrieval.
    
    Attributes:
        user_id: The ID of the user whose courses are being returned.
        courses: List of courses with their details.
        source: The data source ("redis" or "api").
        total_courses: Number of courses returned.
    """
    user_id: str = Field(..., description="User identifier")
    courses: List[Course] = Field(..., description="List of user courses")
    total_courses: int = Field(..., description="Total number of courses")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user123",
                "courses": [
                    {
                        "name": "Introduction to Computer Science",
                        "code": "CS101",
                        "current_week": 5,
                        "assignments_by_week": {}
                    }
                ],
                "source": "redis",
                "total_courses": 1
            }
        }


class ErrorResponse(BaseModel):
    """
    Standard error response model.
    
    Attributes:
        error: Error type or category.
        message: Detailed error message.
    """
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Detailed error message")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid user_id format"
            }
        }


class HealthResponse(BaseModel):
    """
    Health check response model.
    
    Attributes:
        status: Application status ("healthy" or "unhealthy").
        redis_connected: Whether Redis connection is active.
        message: Additional information.
    """
    status: str = Field(..., description="Application status")
    redis_connected: bool = Field(..., description="Redis connection status")
    message: str = Field(..., description="Status message")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "redis_connected": True,
                "message": "All systems operational"
            }
        }
