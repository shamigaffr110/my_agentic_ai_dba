# =========================================================
# FastAPI Application - v2.0.0
# Autonomous AI DBA Operations Platform
# =========================================================

from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.web.routes import router

# =========================================================
# AUTH MIDDLEWARE
# =========================================================

PUBLIC_PATHS = {"/auth/login", "/auth/logout", "/static", "/favicon.ico", "/api/health"}


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Allow public paths and static files
        if any(path.startswith(p) for p in PUBLIC_PATHS):
            return await call_next(request)

        # Check for access token cookie
        token = request.cookies.get("access_token")
        if not token:
            return RedirectResponse(url="/auth/login", status_code=302)

        # Validate token
        try:
            from app.auth.auth_manager import decode_token
            token_data = decode_token(token)
            if not token_data:
                response = RedirectResponse(url="/auth/login", status_code=302)
                response.delete_cookie("access_token")
                return response
        except Exception:
            return RedirectResponse(url="/auth/login", status_code=302)

        return await call_next(request)


# =========================================================
# APP INSTANCE
# =========================================================

app = FastAPI(
    title="Autonomous AI DBA Operations Platform",
    version="2.0.0",
    description="AI-Powered Database Administration with Agentic NLP and HITL Governance"
)

# Add auth middleware
app.add_middleware(AuthMiddleware)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include all routes
app.include_router(router)
