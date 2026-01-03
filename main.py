"""
SSO project - universal authorization and permission management for other services.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.internal import projects_router, users_router, groups_router, permissions_router, external_objects_router
from api.v1 import auth_router, permissions_router as v1_permissions_router, info_router
from middleware.ip_whitelist import IPWhitelistMiddleware

app = FastAPI(
    title="SSO Project",
    description="Universal authorization and permission management for other services",
    version="1.0.0"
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
app.include_router(permissions_router)
app.include_router(external_objects_router)

# Router registration - External API v1
app.include_router(auth_router)
app.include_router(v1_permissions_router)
app.include_router(info_router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "SSO Project API",
        "version": "1.0.0",
        "docs": "/docs",
        "internal_api": "/api/internal/*",
        "external_api": "/api/v1/*"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}
