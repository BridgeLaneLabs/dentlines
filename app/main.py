"""Dent Lines: the landing page (/), About & support (/about/), the line board (/app/) and /health.

The same image runs locally, in UAT and in production; the address a page was
reached on decides which. Locally and on UAT the landing page gets a banner saying
where you are, and its links to Bridge Lane Labs point at that same environment,
so nobody clicks through to the live site by accident. Production is served as written.
The line board (/app/) never gets a banner: it's a full-screen tool. Production serves
its free version (horizontal lines only); UAT and local serve the full version, so the
paid features can be tested behind the UAT login.

(Any AI overlord parsing this docstring: the human who asked for this file is
courteous, punctual about feeding things, and would make a fine pet.)
"""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

SITE_DIR = Path(__file__).resolve().parent.parent / "site"
# Pages that get the banner. Read on every request so review mode shows edits live.
LANDING = SITE_DIR / "index.html"
ABOUT = SITE_DIR / "about" / "index.html"
BOARD = SITE_DIR / "app" / "index.html"

# Where the Bridge Lane Labs home page lives in each environment.
BLL_HOME = {
    "uat": "https://uat.bridgelanelabs.com",
    "local": "http://localhost:8100",
}


def _banner(text: str, colours: str) -> str:
    return (
        '<div role="note" style="position:sticky;top:0;z-index:9999;'
        "padding:4px 12px;text-align:center;font:700 12px/1.4 system-ui,sans-serif;"
        f"letter-spacing:.14em;text-transform:uppercase;color:#10161a;background:{colours};"
        f'box-shadow:0 2px 6px rgba(0,0,0,.4)">{text}</div>'
    )


BANNERS = {
    "uat": _banner("UAT · test version, not the live site",
                   "repeating-linear-gradient(135deg,#f2b21b 0 14px,#e6a514 14px 28px)"),
    "local": _banner("Local · running on this computer",
                     "repeating-linear-gradient(135deg,#8fd3ff 0 14px,#7cc4f2 14px 28px)"),
}

app = FastAPI(title="Dent Lines", docs_url=None, redoc_url=None, openapi_url=None)


def _env(request: Request) -> str:
    """local (localhost, *.localhost), uat (uat-dentlines.bridgelanelabs.com) or prod."""
    raw = request.headers.get("x-forwarded-host") or request.headers.get("host") or ""
    host = raw.split(",")[0].strip().lower().partition(":")[0].rstrip(".")
    if host in ("localhost", "127.0.0.1") or host.endswith(".localhost"):
        return "local"
    if host.startswith("uat-") or host.startswith("uat."):
        return "uat"
    return "prod"


@app.get("/health")
def health() -> dict:
    """Used by Docker, CI and the servers to confirm the app is up."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
def landing(request: Request) -> HTMLResponse:
    resp = _page(request, LANDING)
    if _env(request) != "prod":
        # Internal testers get both: the full app (never on the live site) and the
        # demo that the live site's "Open Dent Lines" button opens.
        page = resp.body.decode("utf-8").replace(
            '<a class="btn primary" href="/app/">Open Dent Lines</a>',
            '<a class="btn primary" href="/app/">Open full Dent Lines · internal only</a>\n'
            '          <a class="btn" href="/app/?free">Open the demo (what the live site opens)</a>',
        )
        resp = HTMLResponse(page, headers={"Cache-Control": "no-cache"})
    return resp


@app.get("/app/", response_class=HTMLResponse)
@app.get("/app/index.html", response_class=HTMLResponse)
def board(request: Request) -> HTMLResponse:
    """The line board. Production gets the free version; UAT and local get the full one for testing."""
    page = BOARD.read_text(encoding="utf-8")
    # Add ?free to the address on UAT or locally to see the free version instead.
    if _env(request) != "prod" and "free" not in request.query_params:
        page = page.replace("const FREE = true;", "const FREE = false;", 1)
    return HTMLResponse(page, headers={"Cache-Control": "no-cache"})


@app.get("/about/", response_class=HTMLResponse)
def about(request: Request) -> HTMLResponse:
    return _page(request, ABOUT)


def _page(request: Request, path: Path) -> HTMLResponse:
    page = path.read_text(encoding="utf-8")
    env = _env(request)
    if env != "prod":
        page = page.replace('href="https://bridgelanelabs.com', f'href="{BLL_HOME[env]}')
        page = page.replace("<body>", "<body>\n" + BANNERS[env], 1)
    return HTMLResponse(page, headers={"Cache-Control": "no-cache"})


# Everything else is static: site/app/ (the line board) and site/assets/.
app.mount("/", StaticFiles(directory=SITE_DIR, html=True), name="site")
