# Course Assistant API

A FastAPI-based REST API for retrieving and managing user course data with Redis caching capabilities. This API implements a cache-aside pattern to optimize data retrieval performance and reduce load on external systems.

## Features

- 🚀 **Fast API**: Built with FastAPI for high performance and automatic API documentation
- 📦 **Redis Caching**: Intelligent caching layer with configurable TTL
- 🔄 **Cache-Aside Pattern**: Automatic cache management with fallback to external API
- 📝 **Type Safety**: Full Pydantic model validation for requests and responses
- 📊 **Comprehensive Logging**: Detailed logging for debugging and monitoring
- 🔍 **Health Checks**: Built-in health check endpoint for service monitoring
- 📖 **Auto Documentation**: Interactive API docs at `/docs` and `/redoc`
- 🌐 **CORS Support**: Configurable CORS middleware for cross-origin requests

## Architecture

```
course-assistant-connector/
├── main.py                      # FastAPI application entry point
├── config.py                    # Configuration management
├── requirements.txt             # Python dependencies
├── .env.example                 # Example environment variables
├── README.md                    # This file
├── models/
│   ├── __init__.py
│   └── schemas.py              # Pydantic models for API validation
└── services/
    ├── fetchApi.py             # External API integration
    ├── redis.py                # Redis cache management
    └── course_service.py       # Business logic layer
```

## Prerequisites

- Python 3.8 or higher
- Redis server (Azure Cache for Redis or local instance)
- Access to the external courses API

## Installation

1. **Clone the repository**
   ```bash
   cd course-assistant-connector
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your actual configuration values
   ```

## Configuration

The API uses environment variables for configuration. Create a `.env` file in the project root:

### Required Variables

```env
# External API Configuration
CoursesApiUrl=https://your-api-endpoint.com/courses

# Redis Configuration
AzureForRedisHost=your-redis-host.redis.cache.windows.net
AzureForRedisPort=6380
AzureForRedisPassword=your-redis-password
```

### Optional Variables

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=False

# Cache Configuration
REDIS_CACHE_EXPIRATION=1800  # Cache TTL in seconds (default: 30 minutes)
REDIS_SSL=True

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL

# CORS (comma-separated origins)
CORS_ORIGINS=*

# API Timeout
API_TIMEOUT=5  # External API timeout in seconds
```

## Running the Application

### Development Mode

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at:
- **API Endpoint**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### 1. Get User Courses

Retrieve course data for a specific user with automatic caching.

**Endpoint**: `POST /api/v1/courses`

**Request Body**:
```json
{
  "user_id": "user123",
  "force_refresh": false
}
```

**Parameters**:
- `user_id` (body, required): Unique user identifier
- `force_refresh` (body, optional): Force refresh from API, bypassing cache (default: `false`)

**Response**: `200 OK`

```json
{
  "user_id": "user123",
  "courses": [
    {
      "name": "Introduction to Computer Science",
      "code": "CS101",
      "current_week": 5,
      "assignments_by_week": {
        "5": [
          {
            "title": "Lab 5: Data Structures",
            "points": 50.0,
            "due_date": "2026-01-15 23:59",
            "type": "online_upload",
            "instructions": "Complete all exercises in the lab manual",
            "status": "Pending"
          }
        ]
      }
    }
  ],
  "source": "redis",
  "total_courses": 1
}
```

**Example Requests**:

```bash
# Get courses (from cache if available)
curl -X POST http://localhost:8000/api/v1/courses \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123"}'

# Force refresh from API
curl -X POST http://localhost:8000/api/v1/courses \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123", "force_refresh": true}'
```

### 2. Health Check

Check the health status of the API and its dependencies.

**Endpoint**: `GET /health`

**Response**: `200 OK`

```json
{
  "status": "healthy",
  "redis_connected": true,
  "message": "All systems operational"
}
```

**Example Request**:

```bash
curl http://localhost:8000/health
```

### 5. Root

Get basic API information.

**Endpoint**: `GET /`

**Response**: `200 OK`

```json
{
  "name": "Course Assistant API",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/health"
}
```

## Data Flow

### Cache Hit Flow
```
Client Request → API Endpoint → Course Service → Redis Cache → Return Data (source: "redis")
```

### Cache Miss Flow
```
Client Request → API Endpoint → Course Service → Redis (miss) → External API → 
Cache Data → Return Data (source: "api")
```

## Error Handling

The API provides consistent error responses:

```json
{
  "error": "HTTPException",
  "message": "Detailed error message",
  "user_id": "user123"
}
```3

**Common Error Codes**:
- `400 Bad Request`: Invalid user_id or parameters
- `404 Not Found`: User not found or no courses available
- `500 Internal Server Error`: Server or external API errors

## Caching Strategy

The API implements a **cache-aside pattern**:

1. **Check Cache**: First, check if data exists in Redis
2. **Return Cached Data**: If found and valid, return immediately
3. **Fetch from API**: If not cached, fetch from external API
4. **Store in Cache**: Save the fetched data to Redis with TTL
5. **Return Fresh Data**: Return the data to the client

**Cache Key Format**: `Pathway_digitalOperations-courseassistant_functions:{user_id}:courses`

**Default TTL**: 1800 seconds (30 minutes)

## Logging

The application provides comprehensive logging:

```
2026-01-02 10:30:15 - main - INFO - Starting Course Assistant API v1.0.0
2026-01-02 10:30:15 - main - INFO - Configuration validated successfully
2026-01-02 10:30:20 - course_service - INFO - Retrieving courses for user: user123
2026-01-02 10:30:20 - course_service - INFO - Cache HIT for user: user123
```

Configure log level via the `LOG_LEVEL` environment variable.

## Development

### Code Structure

- **main.py**: FastAPI application, routes, and endpoint handlers
- **config.py**: Centralized configuration management
- **models/schemas.py**: Pydantic models for data validation
- **services/course_service.py**: Business logic and caching orchestration
- **services/redis.py**: Redis cache client wrapper
- **services/fetchApi.py**: External API integration and data processing

### Type Safety

The project uses Pydantic for full type validation:

- All API requests and responses are validated
- Type hints throughout the codebase
- Automatic data serialization/deserialization

### Testing

To add tests, uncomment the testing dependencies in `requirements.txt`:

```bash
pip install pytest pytest-asyncio httpx
```

Create test files in a `tests/` directory and run:

```bash
pytest
```

## Scaling Considerations

### Horizontal Scaling

The API is stateless and can be scaled horizontally:

```bash
# Run multiple workers
uvicorn main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Redis Clustering

For high availability, consider:
- Redis Sentinel for automatic failover
- Redis Cluster for distributed caching
- Azure Cache for Redis Premium tier

### Performance Tuning

- Adjust `REDIS_CACHE_EXPIRATION` based on data freshness requirements
- Configure `API_TIMEOUT` to balance responsiveness and reliability
- Monitor cache hit rates to optimize caching strategy

## Monitoring

### Key Metrics to Monitor

- **Cache Hit Rate**: Ratio of cache hits to total requests
- **API Response Time**: Average response time for requests
- **Redis Connection Status**: Monitor Redis connectivity
- **Error Rate**: Track 4xx and 5xx responses

### Health Endpoint

Use the `/health` endpoint for:
- Kubernetes liveness/readiness probes
- Load balancer health checks
- Monitoring system integration

## Troubleshooting

### Redis Connection Issues

**Problem**: `Redis health check failed: Connection refused`

**Solution**:
1. Verify Redis host and port configuration
2. Check Redis password is correct
3. Ensure Redis SSL settings match your server configuration
4. Verify network connectivity to Redis server

### External API Timeout

**Problem**: `Error fetching courses from API: timeout`

**Solution**:
1. Increase `API_TIMEOUT` in environment variables
2. Check external API endpoint is accessible
3. Verify `CoursesApiUrl` is correct
4. Check network/firewall settings

### Cache Data Format Issues

**Problem**: `Invalid JSON in cache`

**Solution**:
The API automatically handles JSON deserialization. If issues persist:
1. Clear the problematic cache entry using the invalidate endpoint
2. Verify Redis data encoding settings
3. Check logs for serialization errors

## Security Considerations

- **Environment Variables**: Never commit `.env` files to version control
- **API Keys**: Store sensitive credentials securely
- **CORS**: Configure `CORS_ORIGINS` appropriately for production
- **SSL/TLS**: Use HTTPS in production environments
- **Redis SSL**: Enable SSL for Redis connections in production

## License

[Your License Here]

## Support

For issues, questions, or contributions, please contact the development team.

## Changelog

### Version 1.0.0 (2026-01-02)
- Initial release
- Redis caching implementation
- FastAPI REST API
- Health check endpoint
- Comprehensive documentation
