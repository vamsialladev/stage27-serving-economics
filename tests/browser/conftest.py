from __future__ import annotations

import os
import threading

import pytest
from helpers import copy_db

pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="session")
def browser():
    from playwright.sync_api import Error, sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Error as exc:
            if os.environ.get("CI"):
                raise
            pytest.skip(f"Chromium is not installed: {exc}")
        yield b
        b.close()


def serve(db):
    from meridian.web import server
    s = server.make_server(db)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://localhost:{s.server_address[1]}", s.RequestHandlerClass.app
    s.shutdown()
    s.server_close()
    s.RequestHandlerClass.app.desk.provider.close()
    s.RequestHandlerClass.app.db.close()


@pytest.fixture
def serving_site(demo27_run, tmp_path, monkeypatch):
    """After Stage 27's demo, with its reports."""
    monkeypatch.setenv("MERIDIAN_OUT", str(demo27_run[1]))
    yield from serve(copy_db(demo27_run[2], tmp_path / "serving.db"))


@pytest.fixture
def serving_day(demo27_run, demo29_run, tmp_path, monkeypatch):
    """The first price list is there. Nobody has recommended anything."""
    from meridian.stages import s27_pipeline
    monkeypatch.setenv("MERIDIAN_OUT", str(demo27_run[1]))
    db = copy_db(demo29_run[2], tmp_path / "day27.db")
    s27_pipeline.fresh(db)
    yield from serve(db)


@pytest.fixture
def open_page(browser, request):
    """Open a page as a persona. Any console error or failed request ends the test unless it is expected."""
    sites = ("serving_site", "serving_day",)
    site = next(request.getfixturevalue(n) for n in sites if n in request.fixturenames)
    contexts, problems = [], []

    def go(path, user="u-etec-platform", width=1280, dark=False, expect_errors=False):
        ctx = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce",
                                  color_scheme="dark" if dark else "light")
        ctx.add_cookies([{"name": "persona", "value": user, "url": site[0]}])
        page = ctx.new_page()
        if not expect_errors:
            page.on("console", lambda m: problems.append(f"{path}: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: problems.append(f"{path}: {e}"))
            page.on("requestfailed", lambda r: problems.append(f"{path}: {r.url} failed"))
        page.goto(site[0] + path)
        contexts.append(ctx)
        return page
    yield go
    for c in contexts:
        c.close()
    assert problems == []
