"""
Course service module for handling business logic.

This module provides the CourseService class that orchestrates data retrieval
from either Redis cache or the external API, implementing a cache-aside pattern.
"""

import json
import logging
from typing import List, Dict, Any, Tuple

from services.redis_cache_service import StudentCache
from services.api_service import get_courses_from_api


class CourseService:
    """
    Service layer for managing course data retrieval with Redis caching.

    This class implements a cache-aside pattern where data is first checked in Redis,
    and if not found, retrieved from the external API and cached for future requests.

    Attributes:
        cache: StudentCache instance for Redis operations.
    """

    def __init__(self, cache_expiration: int = 1800):
        """
        Initialize the CourseService with a Redis cache.

        Args:
            cache_expiration: Cache expiration time in seconds (default 30 minutes).
        """
        self.cache = StudentCache(expiration_time=cache_expiration)
        logging.info(
            f"CourseService initialized with cache expiration: {cache_expiration}s"
        )

    def get_user_courses(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve course data for a user, using cache when available.

        This method implements the following flow:
        1. Check if data exists in Redis cache
        2. If cached data exists, deserialize and return it
        3. If not cached, fetch from API
        4. Store the API response in cache

        Args:
            user_id: The unique identifier of the user.

        Returns:
            A list of course dictionaries with detailed information

        Raises:
            ValueError: If user_id is empty or invalid.
            Exception: If both Redis and API retrieval fail.
        """
        if not user_id or not user_id.strip():
            raise ValueError("user_id cannot be empty")

        user_id = user_id.strip()

        # Try to get data from Redis cache
        try:
            logging.info(f"Checking cache existence for user {user_id}")
            if self.cache.exists(user_id):
                courses = self.cache.get(user_id)
                json_courses = (
                    json.loads(courses) if isinstance(courses, str) else courses
                )

                logging.info(f"Returning cached courses for user {user_id}")
                return json_courses

            logging.info(f"No cache found for user {user_id}, fetching from API")
            courses = get_courses_from_api(user_id)
            if courses:
                self.cache.set(user_id, json.dumps(courses))
                logging.info(f"Cached courses for user {user_id}")

            logging.info(f"Returning courses from API for user {user_id}")
            return courses

        except Exception as e:
            logging.error(f"Error retrieving from cache for user {user_id}: {e}")

    def check_cache_exists(self, user_id: str) -> bool:
        """
        Check if cached data exists for a user without retrieving it.

        Args:
            user_id: The unique identifier of the user.

        Returns:
            True if cached data exists, False otherwise.
        """
        try:
            return self.cache.exists(user_id)
        except Exception as e:
            logging.error(f"Error checking cache existence for user {user_id}: {e}")
            return False
