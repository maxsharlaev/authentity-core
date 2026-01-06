"""
IP whitelist middleware for internal API.
"""
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from ipaddress import ip_address, ip_network
from typing import List
from config import get_settings

settings = get_settings()

# IP whitelist from configuration
ALLOWED_NETWORKS = [
    ip_network("10.0.0.0/8"),      # Private network
    ip_network("172.16.0.0/12"),   # Private network
    ip_network("192.168.0.0/16"),  # Private network
    ip_network("127.0.0.0/8"),     # Localhost
]


async def check_ip_whitelist(request: Request):
    """
    Check if request IP is in whitelist.
    
    Raises:
        HTTPException: If IP is not allowed
    """
    client_ip = request.client.host
    
    # Handle X-Forwarded-For header (if behind proxy)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
    
    # Handle X-Real-IP header (alternative proxy header)
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        client_ip = real_ip.strip()
    
    try:
        ip = ip_address(client_ip)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid IP address"
        )
    
    # Check if IP is in allowed networks
    for network in ALLOWED_NETWORKS:
        if ip in network:
            return
    
    # Check additional IPs from config (if any)
    additional_ips = getattr(settings, "INTERNAL_API_ALLOWED_IPS", [])
    for allowed_ip in additional_ips:
        try:
            if ip == ip_address(allowed_ip):
                return
        except ValueError:
            continue
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="IP address not allowed for internal API"
    )


class IPWhitelistMiddleware(BaseHTTPMiddleware):
    """Middleware for IP whitelist check on internal API routes."""
    
    async def dispatch(self, request: Request, call_next):
        # Only check IP whitelist for internal API routes
        if request.url.path.startswith("/api/internal"):
            try:
                await check_ip_whitelist(request)
            except HTTPException as e:
                # Re-raise HTTPException (it will be handled by FastAPI)
                raise e
            except Exception as e:
                # Handle any other exceptions
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"IP whitelist check failed: {str(e)}"
                )
        
        response = await call_next(request)
        return response















