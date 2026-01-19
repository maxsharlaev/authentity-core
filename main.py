"""
AuthentityCore - universal authorization and permission management for other services.
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from api.internal import projects_router, users_router, groups_router, groups_all_router, permissions_router, permissions_all_router, external_objects_router, external_objects_all_router
from api.v1 import auth_router, permissions_router as v1_permissions_router, info_router, users_router as v1_users_router, groups_router as v1_groups_router, external_objects_router as v1_external_objects_router
from middleware.ip_whitelist import IPWhitelistMiddleware
from cache import close_redis


async def cleanup_expired_auth_requests_task():
    """Background task to clean up expired authorization requests."""
    from database.session import AsyncSessionLocal
    from repositories.authorization_request_repository import AuthorizationRequestRepository
    
    while True:
        try:
            async with AsyncSessionLocal() as session:
                repo = AuthorizationRequestRepository(session)
                await repo.invalidate_expired_pending()
                deleted = await repo.delete_expired()
                if deleted > 0:
                    print(f"Cleaned up {deleted} expired auth requests")
                await session.commit()
        except Exception as e:
            print(f"Error in cleanup task: {e}")
        
        # Run every 5 minutes
        await asyncio.sleep(300)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    from config import get_settings
    settings = get_settings()
    
    # Start background cleanup task
    cleanup_task = asyncio.create_task(cleanup_expired_auth_requests_task())
    
    yield
    
    # Shutdown
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
    
    await close_redis()

app = FastAPI(
    title="AuthentityCore",
    description="Universal authorization and permission management for other services",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# IP whitelist middleware for internal API
app.add_middleware(IPWhitelistMiddleware)

# Router registration - Internal API
app.include_router(projects_router)
app.include_router(users_router)
app.include_router(groups_router)
app.include_router(groups_all_router)
app.include_router(permissions_router)
app.include_router(permissions_all_router)
app.include_router(external_objects_router)
app.include_router(external_objects_all_router)

# Router registration - External API v1
app.include_router(auth_router)
app.include_router(v1_permissions_router)
app.include_router(info_router)
app.include_router(v1_users_router)
app.include_router(v1_groups_router)
app.include_router(v1_external_objects_router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AuthentityCore API",
        "version": "1.0.0",
        "docs": "/docs",
        "internal_api": "/api/internal/*",
        "external_api": "/api/v1/*"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/test-ip")
async def test_ip(request: Request):
    """Test endpoint to check IP whitelist (for debugging)."""
    from middleware.ip_whitelist import check_ip_whitelist
    
    client_ip = request.client.host
    forwarded_for = request.headers.get("X-Forwarded-For")
    real_ip = request.headers.get("X-Real-IP")
    
    try:
        # Try to check IP whitelist
        await check_ip_whitelist(request)
        return {
            "status": "allowed",
            "client_ip": client_ip,
            "forwarded_for": forwarded_for,
            "real_ip": real_ip,
            "message": "IP is in whitelist"
        }
    except Exception as e:
        return {
            "status": "blocked",
            "client_ip": client_ip,
            "forwarded_for": forwarded_for,
            "real_ip": real_ip,
            "error": str(e)
        }
