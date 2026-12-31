"""Exercise the unmodified reference validator in a real browser worker."""
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from build_schema_site import ROOT

SITE = ROOT / '_site'
SHOTS = ROOT / 'portal-screenshots'

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass

def main():
    bundle=json.loads((SITE/'validator-bundle.json').read_text(encoding='utf-8'))
    assert bundle['standard_version']=='0.6.0'
    expected={ex['id']:ex for ex in bundle['examples']}
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(SITE)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    errors=[];sent=[]
    SHOTS.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            context=browser.new_context(viewport={'width':1440,'height':1000},locale='en-US',accept_downloads=True)
            page=context.new_page();page.on('pageerror',lambda e: errors.append(str(e)));page.on('request',lambda r: sent.append((r.method,r.url,r.post_data)))
            page.goto(base+'#try/check')
            expect(page.locator('#eai-result')).to_contain_text('Recorded example result',timeout=20000)
            expect(page.locator('#eai-result')).to_contain_text('Checked in your browser',timeout=115000)
            expect(page.locator('#eai-result')).to_contain_text('Unknowns remain')
            expect(page.locator('#eai-result')).to_contain_text('What remains unknown')
            with page.expect_download() as info:
                page.locator('#eai-download-result').click()
            actual=json.loads(Path(info.value.path()).read_text(encoding='utf-8'))
            assert actual==expected['EX-EDI-CLOSE-001']['result'], 'Live browser output differs from pinned reference'
            page.screenshot(path=str(SHOTS/'workbench-desktop.png'),full_page=True)
            page.locator('#eai-example').select_option('EX-EDI-GP-001')
            expect(page.locator('#eai-result')).to_contain_text('Recorded example result')
            page.locator('#eai-run').click()
            expect(page.locator('#eai-result')).to_contain_text('Checked in your browser',timeout=30000)
            with page.expect_download() as info:
                page.locator('#eai-download-result').click()
            assert json.loads(Path(info.value.path()).read_text(encoding='utf-8'))==expected['EX-EDI-GP-001']['result']
            page.locator('#eai-example').select_option('custom')
            page.locator('#eai-input').fill('{"a":1,"a":2}')
            page.locator('#eai-run').click()
            expect(page.locator('#eai-result')).to_contain_text('Duplicate JSON member name',timeout=30000)
            case=dict(expected['EX-EDI-GP-001']['case']);case['standard_version']='invalid'
            page.locator('#eai-input').fill(json.dumps(case));page.locator('#eai-run').click()
            expect(page.locator('#eai-result')).to_contain_text('Check stopped',timeout=30000)
            with page.expect_download() as info:
                page.locator('#eai-download-result').click()
            assert json.loads(Path(info.value.path()).read_text(encoding='utf-8'))['conformance']=='non_conformant'
            assert not [(m,u) for m,u,body in sent if m not in ('GET','HEAD') or body], 'Case data must not be sent over HTTP'
            page.close();context.close()
            # First visit language, practical next clicks and privacy-preserving policy template.
            mobile=browser.new_context(viewport={'width':393,'height':852},locale='nl-NL',is_mobile=True,has_touch=True,accept_downloads=True,permissions=['clipboard-read','clipboard-write']);p2=mobile.new_page();p2.on('pageerror',lambda e:errors.append(str(e)))
            p2.goto(base);expect(p2.locator('html')).to_have_attribute('lang','nl')
            expect(p2.locator('.use-first a[href="#try/check"]')).to_have_text('Probeer EAI')
            expect(p2.locator('.use-first a[href="#try/connect"]')).to_have_text('Koppel EAI Standard aan je tool')
            expect(p2.locator('.use-first a[href="#try/policy"]')).to_have_text('Gebruik EAI Standard voor je AI-beleid')
            p2.screenshot(path=str(SHOTS/'first-visit-direct-nl.png'),full_page=False)
            p2.locator('.use-first a[href="#try/connect"]').click()
            expect(p2.locator('#eai-copy-prompt')).to_be_visible()
            expect(p2.locator('.workbench-tabs a[href="#try/policy"]')).to_have_text('Gebruik EAI Standard voor je AI-beleid')
            p2.locator('#eai-copy-prompt').click();expect(p2.locator('#eai-copy-prompt')).to_have_text('Gekopieerd')
            text=p2.evaluate('navigator.clipboard.readText()');assert 'EAI Standard 0.6.0' in text and bundle['source_commit'] in text
            assert p2.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
            p2.screenshot(path=str(SHOTS/'workbench-mobile-connect.png'),full_page=True)
            p2.locator('a[href="#try/policy"]').click();p2.locator('[data-policy-field="goal"]').fill('Eigen redenering zichtbaar maken')
            with p2.expect_download() as info:p2.locator('#eai-download-policy').click()
            assert 'Eigen redenering zichtbaar maken' in Path(info.value.path()).read_text(encoding='utf-8')
            p2.locator('#language').click();expect(p2.locator('html')).to_have_attribute('lang','en');p2.reload();expect(p2.locator('html')).to_have_attribute('lang','en')
            assert not errors, errors
            browser.close()
    finally:server.shutdown()
    print('Browser workbench checks: exact pinned reference parity, changed input, duplicate JSON rejection, no case transmission, Dutch default, integration prompt and policy download.')

if __name__=='__main__':main()
