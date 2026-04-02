"""
Deliberately fragile FastAPI app with full OpenTelemetry + Prometheus instrumentation.
Includes toggleable failure modes for chaos engineering demos.
"""
import os
import time
import random
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource

logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp":"%(asctime)s","level":"%(levelname)s","service":"demo-app","message":"%(message)s"}',
)
logger = logging.getLogger("demo-app")

resource = Resource.create({"service.name": "demo-app", "service.version": "1.0.0"})
tracer_provider = TracerProvider(resource=resource)
tracer_provider.add_span_processor(
    BatchSpanExporter(
        OTLPSpanExporter(
            endpoint=os.getenv("OTEL_COLLECTOR_ENDPOINT", "otel-collector:4317"),
            insecure=True,
        )
    )
)
trace.set_tracer_provider(tracer_provider)
tracer = trace.get_tracer("demo-app")

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "Request latency",
    ["method", "endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
)
ACTIVE_REQUESTS = Gauge("http_active_requests", "In-flight requests")
ERROR_RATE = Counter("http_errors_total", "Total errors", ["endpoint", "error_type"])

FAILURE_MODES = {
    "latency_spike": False,
    "error_burst": False,
    "memory_leak": False,
    "cpu_burn": False,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting up")
    yield
    logger.info("Application shutting down")


app = FastAPI(title="Observability Demo App", lifespan=lifespan)
FastAPIInstrumentor.instrument_app(app)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    ACTIVE_REQUESTS.inc()
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    REQUEST_COUNT.labels(request.method, request.url.path, response.status_code).inc()
    REQUEST_DURATION.labels(request.method, request.url.path).observe(duration)
    ACTIVE_REQUESTS.dec()
    return response


@app.get("/health")
async def health():
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/products")
async def list_products():
    with tracer.start_as_current_span("db.query.products") as span:
        span.set_attribute("db.system", "postgresql")
        time.sleep(random.uniform(0.01, 0.05))
    return {"products": [{"id": i, "name": f"Product {i}"} for i in range(50)]}


@app.post("/orders")
async def create_order():
    with tracer.start_as_current_span("order.create") as span:
        if FAILURE_MODES["latency_spike"]:
            delay = random.uniform(2.0, 5.0)
            span.set_attribute("failure.injected", "latency_spike")
            logger.warning(f"Latency spike injected: {delay:.2f}s")
            time.sleep(delay)
        if FAILURE_MODES["error_burst"] and random.random() < 0.3:
            ERROR_RATE.labels("/orders", "injected_500").inc()
            raise HTTPException(status_code=500, detail="Injected failure")
        with tracer.start_as_current_span("payment.process"):
            time.sleep(random.uniform(0.05, 0.15))
        with tracer.start_as_current_span("inventory.reserve"):
            time.sleep(random.uniform(0.02, 0.08))
    return {"order_id": random.randint(10000, 99999), "status": "confirmed"}


@app.get("/compute")
async def compute_heavy():
    if FAILURE_MODES["cpu_burn"]:
        end = time.time() + 2
        while time.time() < end:
            _ = sum(i * i for i in range(1000))
    return {"result": "computed"}


@app.post("/chaos/{mode}")
async def toggle_chaos(mode: str, enable: bool = True):
    if mode not in FAILURE_MODES:
        raise HTTPException(status_code=400, detail=f"Unknown mode: {mode}")
    FAILURE_MODES[mode] = enable
    logger.warning(f"Chaos mode '{mode}' set to {enable}")
    return {"mode": mode, "enabled": enable}


@app.get("/metrics")
async def prometheus_metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
