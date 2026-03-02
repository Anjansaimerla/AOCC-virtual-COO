"""AOCC Backend — FastAPI Entry Point

AI Operations Command Center backend server.
Runs Ops Agent + Sales Agent with continuous monitoring, REST API, and WebSocket.
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .core.logger import engine_logger
from .agents.ops_agent import ops_agent
from .agents.sales_agent import sales_agent
from .agents.support_agent import support_agent
from .agents.finance_agent import finance_agent
from .a2a.protocol import a2a_protocol
from .api.routes import router as api_router
from .api.routes_sales import sales_router
from .api.routes_support import support_router
from .api.routes_finance import router as finance_router
from .api.websocket import ws_ops_endpoint, ws_sales_endpoint, ws_support_endpoint, ws_finance_endpoint


# ─── Lifespan ──────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    engine_logger.info("=" * 60)
    engine_logger.info(f"  {settings.APP_NAME} v{settings.VERSION}")
    engine_logger.info("=" * 60)

    # Initialize agents
    engine_logger.info("Initializing Agents...")

    # Register agents with A2A protocol
    a2a_protocol.register_agent("ops", ops_agent)
    a2a_protocol.register_agent("sales", sales_agent)
    a2a_protocol.register_agent("support", support_agent)
    from .agents.finance_agent import finance_agent
    a2a_protocol.register_agent("finance", finance_agent)

    # Initialize agent data stores and AI clients
    await ops_agent.initialize()
    await sales_agent.initialize()
    await support_agent.initialize()
    await finance_agent.initialize()

    engine_logger.info("🟢 Ops Agent monitoring started")
    engine_logger.info("💰 Sales Agent monitoring started")
    engine_logger.info("🎧 Support Agent monitoring started")
    engine_logger.info("🏦 Finance Agent monitoring started")

    # Start continuous monitoring loops
    engine_logger.info("Starting continuous monitoring loops...")
    ops_monitoring = asyncio.create_task(ops_agent.start_monitoring())
    sales_monitoring = asyncio.create_task(sales_agent.start_monitoring())
    support_monitoring = asyncio.create_task(support_agent.start_monitoring())
    finance_monitoring = asyncio.create_task(finance_agent.start_monitoring())

    yield

    # Shutdown
    engine_logger.info("Shutting down...")
    
    ops_agent.stop_monitoring()
    sales_agent.stop_monitoring()
    support_agent.stop_monitoring()
    finance_agent.stop_monitoring()

    ops_monitoring.cancel()
    sales_monitoring.cancel()
    support_monitoring.cancel()
    finance_monitoring.cancel()
    try:
        await ops_monitoring
    except asyncio.CancelledError:
        pass
    try:
        await sales_monitoring
    except asyncio.CancelledError:
        pass
    try:
        await support_monitoring
    except asyncio.CancelledError:
        pass
    try:
        await finance_monitoring
    except asyncio.CancelledError:
        pass
    engine_logger.info("Goodbye! 👋")


# ─── App ───────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)

# CORS — allow the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routes
app.include_router(api_router, prefix="/api")
app.include_router(sales_router, prefix="/api")
app.include_router(support_router, prefix="/api")
app.include_router(finance_router, prefix="/api")

# WebSocket
app.websocket("/ws/ops")(ws_ops_endpoint)
app.websocket("/ws/sales")(ws_sales_endpoint)
app.websocket("/ws/support")(ws_support_endpoint)
app.websocket("/ws/finance")(ws_finance_endpoint)


# Health check
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "gemini_enabled": settings.has_gemini_key,
        "agents": {
            "ops": ops_agent.status,
            "sales": sales_agent.status,
            "support": support_agent.status,
            "finance": finance_agent.status,
        },
    }


# ─── Run ───────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
