from fastapi import FastAPI
import uvicorn
import sys
import os

# Add the parent directory to sys.path so we can import from existing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.middlewares import setup_cors

app = FastAPI(
    title="Divano API",
    description="Backend API for the Costume Rental Management System",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Enable CORS
setup_cors(app)

# Import and include routers
from server.routers import users, clients

app.include_router(users.router, prefix="/api")
app.include_router(clients.router, prefix="/api")


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Divano API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
