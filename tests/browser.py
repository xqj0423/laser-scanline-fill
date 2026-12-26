"""Run the embedded suite offline, then inspect the actual downloaded DXF."""
import os
import re
from pathlib import Path

import ezdxf
from playwright.sync_api import sync_playwright


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 900}, offline=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.locator("#tests").click()
    report = page.locator("#testReport").inner_text()
    match = re.search(r"(\d+)/(\d+) 通过\s*$", report)
    assert match, report
    passed, total = map(int, match.groups())
    assert passed == total >= 18, report
    page.locator("button[type=submit]").click()
    with page.expect_download() as event:
        page.locator("#exportDxf").click()
    doc = ezdxf.readfile(event.value.path())
    audit = doc.audit()
    assert not audit.errors and not audit.fixes
    assert doc.units == 4  # millimeters
    contours = doc.modelspace().query('LWPOLYLINE[layer=="CONTOUR"]')
    lines = doc.modelspace().query('LINE[layer=="HATCH"]')
    assert len(contours) == 2 and all(item.closed for item in contours)
    assert len(lines) == 6 and all(item.dxf.start != item.dxf.end for item in lines)
    assert not errors, errors
    print(width, passed, "passed,", len(contours), "contours,", len(lines), "lines")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL"))
        for width in (1440, 390):
            check(browser, width)
        browser.close()
