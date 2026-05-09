from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import kpis, tickets, workload, correlations, insights, dashboard, rag
from .config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown

app = FastAPI(
    title="IT Ops Performance Insights",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(kpis.router)
app.include_router(tickets.router)
app.include_router(workload.router)
app.include_router(correlations.router)
app.include_router(insights.router)
app.include_router(dashboard.router)
app.include_router(rag.router)  # RAG AI Assistant

@app.get("/")
def health():
    return {"status": "ok", "message": "API running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "IT Ops Performance Insights"}
