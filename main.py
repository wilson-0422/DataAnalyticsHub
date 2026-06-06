from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
import os

from config import APP_TITLE, APP_VERSION, APP_DESCRIPTION
from database import init_db

from routes.auth_routes import router as auth_router
from routes.dataset_routes import router as dataset_router
from routes.query_routes import router as query_router
from routes.chart_routes import router as chart_router
from routes.report_routes import router as report_router

app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

app.include_router(auth_router, prefix="/auth", tags=["认证"])
app.include_router(dataset_router, prefix="/datasets", tags=["数据集"])
app.include_router(query_router, prefix="/queries", tags=["查询"])
app.include_router(chart_router, prefix="/charts", tags=["图表"])
app.include_router(report_router, prefix="/reports", tags=["报表"])


@app.on_event("startup")
async def startup_event():
    init_db()
    from seed import seed_data
    seed_data()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "title": "仪表板"})


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": APP_VERSION}


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return templates.TemplateResponse("base.html", {
        "request": request,
        "title": "404 - 页面未找到",
        "content": """
        <div class="text-center mt-5">
            <h1 class="display-1">404</h1>
            <p class="lead">页面未找到</p>
            <a href="/" class="btn btn-primary">返回首页</a>
        </div>
        """
    }, status_code=404)


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    return templates.TemplateResponse("base.html", {
        "request": request,
        "title": "500 - 服务器错误",
        "content": """
        <div class="text-center mt-5">
            <h1 class="display-1">500</h1>
            <p class="lead">服务器内部错误</p>
            <a href="/" class="btn btn-primary">返回首页</a>
        </div>
        """
    }, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)