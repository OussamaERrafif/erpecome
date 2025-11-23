import time
from typing import Dict
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict
from datetime import datetime, timedelta


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple in-memory rate limiting middleware.
    For production, consider using Redis or a dedicated rate limiting service.
    """
    
    def __init__(
        self,
        app,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000
    ):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        
        # Store request timestamps per IP
        self.request_times: Dict[str, list] = defaultdict(list)
    
    def _clean_old_requests(self, ip: str, current_time: datetime):
        """Remove requests older than 1 hour"""
        cutoff_time = current_time - timedelta(hours=1)
        self.request_times[ip] = [
            req_time for req_time in self.request_times[ip]
            if req_time > cutoff_time
        ]
    
    def _check_rate_limit(self, ip: str) -> tuple[bool, str]:
        """Check if the IP has exceeded rate limits"""
        current_time = datetime.now()
        
        # Clean old requests
        self._clean_old_requests(ip, current_time)
        
        # Get request counts
        requests_last_minute = sum(
            1 for req_time in self.request_times[ip]
            if req_time > current_time - timedelta(minutes=1)
        )
        requests_last_hour = len(self.request_times[ip])
        
        # Check limits
        if requests_last_minute >= self.requests_per_minute:
            return False, f"Rate limit exceeded: {self.requests_per_minute} requests per minute"
        
        if requests_last_hour >= self.requests_per_hour:
            return False, f"Rate limit exceeded: {self.requests_per_hour} requests per hour"
        
        return True, ""
    
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting during testing
        import os
        if os.environ.get("TESTING") == "true":
            return await call_next(request)
            
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Skip rate limiting for health check endpoints
        if request.url.path in ["/health", "/status", "/api/v1/health"]:
            return await call_next(request)
        
        # Check rate limit
        allowed, message = self._check_rate_limit(client_ip)
        
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=message
            )
        
        # Add request timestamp
        self.request_times[client_ip].append(datetime.now())
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        remaining_minute = self.requests_per_minute - sum(
            1 for req_time in self.request_times[client_ip]
            if req_time > datetime.now() - timedelta(minutes=1)
        )
        
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(max(0, remaining_minute))
        
        return response
