# ruff: noqa: E402
from uvloop import install

install()

from html import escape
from logging import INFO, WARNING, FileHandler, StreamHandler, basicConfig, getLogger

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

getLogger("httpx").setLevel(WARNING)
getLogger("aiohttp").setLevel(WARNING)

LOGGER = getLogger(__name__)

app = FastAPI()

templates = Jinja2Templates(directory="web/templates/")

basicConfig(
    format="[%(asctime)s] [%(levelname)s] - %(message)s",
    datefmt="%d-%b-%y %I:%M:%S %p",
    handlers=[FileHandler("log.txt"), StreamHandler()],
    level=INFO,
)


@app.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    return templates.TemplateResponse(request, "landing.html")

@app.exception_handler(StarletteHTTPException)
async def http_error(_, exc):
    return HTMLResponse(
        f"<h1>{exc.status_code}: {escape(str(exc.detail))}</h1>",
        status_code=exc.status_code,
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(Exception)
async def server_error(_, exc):
    LOGGER.error(f"wserver: {exc}", exc_info=exc)
    return HTMLResponse("<h1>500: Internal Server Error</h1>", status_code=500)
