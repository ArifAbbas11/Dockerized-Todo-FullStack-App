from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import health, metrics, chat
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware
from .logging_config import setup_logging
import os

# Setup structured logging
setup_logging(service_name="chat-api", log_level=os.getenv("LOG_LEVEL", "INFO"))

app = FastAPI(
    title="Chat API Service",
    description="Chatbot interface and conversation management",
    version="1.0.0"
)

# Add correlation ID middleware (first, so it runs for all requests)
app.add_middleware(CorrelationIdMiddleware)

# Add metrics middleware
app.add_middleware(MetricsMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router)
app.include_router(metrics.router)
app.include_router(chat.router)

@app.get("/")
async def root():
    return {"service": "chat-api", "status": "running"}
