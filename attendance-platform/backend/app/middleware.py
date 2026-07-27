from fastapi import Request, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from .config import get_settings
from .utils.network import get_client_ip, ip_allowed

class CampusNetworkMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == '/api/student/mark-attendance':
            ip = get_client_ip(request)
            if not ip_allowed(ip, get_settings().allowed_cidrs):
                return JSONResponse({'detail': 'Attendance can only be submitted from the campus network.'}, status.HTTP_403_FORBIDDEN)
        return await call_next(request)
