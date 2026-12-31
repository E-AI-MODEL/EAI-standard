"""Exercise the built static portal in a real Chromium browser."""
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from build_schema_site import ROOT

SITE = ROOT / "_site"
SHOTS = ROOT / "portal-screenshots"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def assert_no_overflow(page, context):
    size = page.evaluate("({body: document.documentElement.scrollWidth, viewport: innerWidth})")
    assert size["body"] <= size["viewport"] + 1, f"Horizontal page overflow: {context}: {size}"


def snapshot(page, name):
    page.screenshot(path=str(SHOTS / (name + ".png")), full_page=True, animations="disabled")


def main():
    assert (SITE / "portal-data.json").is_file()
    SHOTS.mkdir(exist_ok=True)
    data = json.loads((SITE / "portal-data.json").read_text(encoding="utf-8"))
    assert data["current"] in data["versions"]
    for version in data["versions"].values():
        assert version["version"] in data["versions"]
        assert version["rules"] and version["schemas"]
        for schema in version["schemas"]:
            assert (SITE / schema["url"]).is_file(), schema["url"]
        assert (SITE / "releases" / version["version"] / "LICENSE").is_file()
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(SITE)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}/"
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 1000}, color_scheme="light")
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url)
            expect(page.locator("#main h1")).to_have_text("A new open standard for education and AI")
            expect(page.locator(".stat").first).to_be_visible()
            current = data["versions"][data["current"]]
            if "implementations/rest-api/README.md" in current["files"] and "docs/independent-conformance-0.6.md" in current["files"]:
                for path in ("implementations/rest-api/README.md", "implementations/reference-validator/README.md", "docs/independent-conformance-0.6.md"):
                    pinned_url = data["repository"] + "/blob/" + current["commit"] + "/" + path
                    expect(page.locator(f'#main a[href="{pinned_url}"]')).to_be_visible()
            if current["version"] == "0.6.0":
                expect(page.locator('[data-home-jump="begin-use"]')).to_be_visible()
                expect(page.locator("#begin-use h2")).to_have_text("Why would you use it?")
                page.locator('[data-home-jump="begin-use"]').click()
                expect(page.locator("#begin-use h2")).to_be_focused()
                page.locator('[data-home-jump="software-use"]').click()
                expect(page.locator("#software-use h2")).to_be_focused()
                expect(page.locator("#software-use")).to_contain_text("Returns structured information")
                page.locator("#nav a[href='#api']").click()
                expect(page.locator("#main h1")).to_have_text("REST API")
                page.locator(".api-contract summary").click()
                expect(page.locator(".api-contract")).to_contain_text("POST /validate/profile/CP-03")
                expect(page.locator(".api-contract")).to_contain_text("GET /standard/rules")
                assert_no_overflow(page, "REST API overview")
                page.locator("#nav a[href='#overview']").click()
                expect(page.locator('[data-intro-case="EX-EDI-GP-001"]')).to_have_attribute("aria-pressed", "true")
                expect(page.locator("#intro-case-detail")).to_contain_text("not yet independent mastery")
                page.locator('[data-intro-case="EX-EDI-CLOSE-001"]').click()
                expect(page.locator('[data-intro-case="EX-EDI-CLOSE-001"]')).to_have_attribute("aria-pressed", "true")
                expect(page.locator("#intro-case-detail")).to_contain_text("The answer alone does not establish independent mastery")
                expect(page.locator("#intro-case-detail a[href='#cases/EX-EDI-CLOSE-001']")).to_be_visible()
                with page.expect_download() as download_info:
                    page.locator('#intro-case-detail [data-download-case="EX-EDI-CLOSE-001"]').click()
                download = download_info.value
                assert download.suggested_filename == "EX-EDI-CLOSE-001.json"
                selected_case = next(x["data"] for x in current["examples"] if x["data"]["id"] == "EX-EDI-CLOSE-001")
                assert json.loads(Path(download.path()).read_text(encoding="utf-8")) == selected_case
                page.locator("#intro-case-detail a[href='#cases/EX-EDI-CLOSE-001']").click()
                expect(page.locator(".case-action").first).to_be_visible()
                page.locator("#nav a[href='#overview']").click()
                page.locator('[data-intro-case="EX-PED-MENTOR-001"]').click()
                expect(page.locator("#intro-case-detail")).to_contain_text("professional interpretation and final judgement remain the mentor")
                page.locator('[data-intro-case="EX-EDI-GP-001"]').click()
            assert_no_overflow(page, "desktop overview")
            snapshot(page, "desktop-overview")
            page.locator("#search").fill("EAI-R034")
            expect(page.locator("#results .search-result").first).to_contain_text("EAI-R034")
            page.locator("#search").press("Enter")
            expect(page.locator("#rule-detail")).to_contain_text("EAI-R034")
            page.locator("#nav a[href='#concepts']").click()
            expect(page.locator(".graph-center")).to_be_visible()
            expect(page.locator(".relation-list")).not_to_be_empty()
            assert_no_overflow(page, "desktop concepts")
            snapshot(page, "desktop-concepts")
            page.locator("#nav a[href='#overview']").click()
            page.locator(".reference-positions summary").click()
            page.locator(".position[data-position='education_native']").click()
            expect(page.locator("#position-filter")).to_have_value("education_native")
            assert page.locator(".items .item:visible").count() < data["versions"][data["current"]]["dictionary"].__len__()
            page.locator("#filter-list").fill("nonexistent-test-key")
            expect(page.locator("#list-empty")).to_be_visible()
            page.locator("#filter-list").fill("")
            page.locator("#nav a[href='#schemas']").click()
            expect(page.locator("#schema-id")).to_contain_text("/schemas/case.schema.json")
            expect(page.locator("#schema-body .field-group").first).to_be_visible()
            page.locator("#schema-body summary").filter(has_text="actors").first.click()
            expect(page.locator("#schema-body details[open]").first).to_be_visible()
            assert_no_overflow(page, "desktop schema")
            snapshot(page, "desktop-schema")
            page.locator("[data-schema-mode='json']").click()
            expect(page.locator("#schema-raw")).to_contain_text('"$id"')
            page.locator("[data-schema-mode='fields']").click()
            page.locator("#nav a[href='#evidence']").click()
            expect(page.locator(".source-card").first).to_be_visible()
            page.locator("#nav a[href='#cases']").click()
            expect(page.locator(".case-action").first).to_be_visible()
            page.locator("#nav a[href='#adapters']").click()
            expect(page.locator(".table-wrap tbody tr").first).to_be_visible()
            page.locator("#nav a[href='#versions']").click()
            expect(page.locator("#schema-diff")).to_contain_text("changed values or fields")
            if len(data["versions"]) > 1:
                older = sorted(data["versions"])[0]
                page.locator("#version").select_option(older)
                expect(page.locator("#main h1")).to_have_text("A new open standard for education and AI")
                expect(page.locator("#version")).to_have_value(older)
                expect(page.locator("[data-intro-case]")).to_have_count(0)
                expect(page.locator("#nav a[href='#api']")).to_have_count(0)
                older_source = data["versions"][older]
                if "implementations/rest-api/README.md" not in older_source["files"]:
                    expect(page.locator('#main a[href$="/implementations/rest-api/README.md"]')).to_have_count(0)
                page.locator("#version").select_option(data["current"])
            page.locator("#language").click()
            expect(page.locator("html")).to_have_attribute("lang", "nl")
            expect(page.locator("#nav")).to_contain_text("Woordenboek")
            expect(page.locator("#main h1")).to_have_text("Een nieuwe open standaard voor onderwijs en AI")
            if data["current"] == "0.6.0":
                expect(page.locator("[data-intro-case]").first).to_have_text("AI geeft een hint")
            page.locator("#theme").click()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            assert_no_overflow(page, "desktop dark")
            snapshot(page, "desktop-dark")
            page.close()

            mobile = browser.new_page(viewport={"width": 393, "height": 852}, device_scale_factor=1,
                                      is_mobile=True, has_touch=True, color_scheme="light")
            mobile.on("pageerror", lambda e: errors.append(str(e)))
            mobile.goto(url)
            expect(mobile.locator("#main h1")).to_have_text("A new open standard for education and AI")
            snapshot(mobile, "mobile-first-visit")
            if data["current"] == "0.6.0":
                mobile.locator('[data-home-jump="begin-use"]').click()
                expect(mobile.locator("#begin-use h2")).to_be_focused()
                mobile.locator('[data-intro-case="EX-EDI-CLOSE-001"]').click()
                expect(mobile.locator("#intro-case-detail")).to_contain_text("The answer alone does not establish independent mastery")
                assert_no_overflow(mobile, "mobile example selection")
            assert_no_overflow(mobile, "mobile overview")
            snapshot(mobile, "mobile-overview")
            mobile.locator("#menu").click()
            expect(mobile.locator("#menu")).to_have_attribute("aria-expanded", "true")
            mobile.locator("#nav a[href='#dictionary']").click()
            expect(mobile.locator("#menu")).to_have_attribute("aria-expanded", "false")
            expect(mobile.locator(".detail .meaning").first).to_be_visible()
            assert_no_overflow(mobile, "mobile dictionary")
            snapshot(mobile, "mobile-dictionary")
            mobile.locator("#menu").click()
            mobile.locator("#nav a[href='#schemas']").click()
            expect(mobile.locator("#schema-id")).to_contain_text("/schemas/case.schema.json")
            assert_no_overflow(mobile, "mobile schema")
            mobile.locator("[data-schema-mode='json']").click()
            expect(mobile.locator("#schema-raw")).to_be_visible()
            assert_no_overflow(mobile, "mobile raw JSON")
            snapshot(mobile, "mobile-schema")
            browser.close()
        assert not errors, errors
        print("Portal browser checks passed: desktop and mobile navigation, search, position filter, schema tree, raw JSON, research, cases, adapters, version comparison, language and theme.")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
