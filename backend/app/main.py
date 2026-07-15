from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.api import auth, product_pns, projects, chambers, work_orders, notifications, chamber_allocations, suts, test_items, automated_tests
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

Base.metadata.create_all(bind=engine)

# ── 增量迁移：为已有数据库补充新列（idempotent）──────────────────
def _run_migrations():
    with engine.connect() as conn:
        migrations = [
            "ALTER TABLE notifications ADD COLUMN notification_type VARCHAR(50)",
        ]
        for sql in migrations:
            try:
                conn.execute(__import__('sqlalchemy').text(sql))
                conn.commit()
            except Exception:
                pass  # 列已存在时 SQLite 会抛异常，忽略即可

_run_migrations()

app = FastAPI(
    title="Lab Management System API",
    description="API for Memory Lab Management System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(product_pns.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(chambers.router, prefix="/api")
app.include_router(work_orders.router, prefix="/api")
app.include_router(chamber_allocations.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
app.include_router(suts.router, prefix="/api/suts", tags=["SUTs"])
app.include_router(test_items.router, prefix="/api/test-items", tags=["Test Items"])
app.include_router(automated_tests.router, prefix="/api/automated-tests", tags=["Automated Tests"])


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    error_details = []
    for error in exc.errors():
        loc = " -> ".join([str(x) for x in error.get("loc", [])])
        msg = error.get("msg", "Unknown error")
        error_details.append(f"[{loc}]: {msg}")
    
    error_msg = "; ".join(error_details)
    print(f"Validation error for {request.url}: {error_msg}")
    return JSONResponse(
        status_code=422,
        content={"detail": f"数据格式错误: {error_msg}"},
    )


@app.exception_handler(Exception)
async def debug_exception_handler(request, exc):
    import traceback
    print(f"Internal Server Error: {str(exc)}")
    print(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": f"服务器内部错误: {str(exc)}", "traceback": traceback.format_exc()},
    )


@app.get("/")
def read_root():
    return {"message": "Lab Management System API", "version": "1.0.0"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
