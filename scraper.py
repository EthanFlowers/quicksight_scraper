import asyncio
import csv
import json
import logging
import os
import pathlib
import sys

from dotenv import load_dotenv
from playwright.async_api import Page, async_playwright
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

load_dotenv()

DASHBOARD_URL = (
    "https://us-east-1.quicksight.aws.amazon.com/sn/account/vault-network-inteview/dashboards/3b1cdcb4-3d00-4612-9ff3-4940982b2e99"
)
USERNAME = os.environ["QUICKSIGHT_USERNAME"]
PASSWORD = os.environ["QUICKSIGHT_PASSWORD"]
OUTPUT_FILE = "output.json"
HEADLESS = False
REQUIRED_FIELDS = {"date", "code", "registrations", "ftds", "state"}
CLEANUP_CSV_DOWNLOADS = True

CHROME_PROFILE = pathlib.Path(__file__).parent / "chrome_profile"
CHROME_DOWNLOADS = pathlib.Path(__file__).parent / "downloads"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

async def login(page: Page) -> None:
    email_sel = (
        'input[id="username-input"], input[autocomplete="username"]'    )
    try:
        await page.locator(email_sel).first.wait_for(state="visible", timeout=15_000)
        log.info("Entering email")
        await page.locator(email_sel).first.fill(USERNAME)
        await page.locator('button:has-text("next")').first.click()
        await page.wait_for_load_state("networkidle", timeout=15_000)
    except Exception:
        log.warning("Email field did not appear — may already be authenticated")

    password_sel = 'input[type="password"]'
    try:
        await page.locator(password_sel).first.wait_for(state="visible", timeout=15_000)
        log.info("Entering password")
        await page.locator(password_sel).first.fill(PASSWORD)
        await page.locator('button:has-text("sign in")').first.click()
        await page.wait_for_load_state("networkidle", timeout=30_000)
    except Exception:
        log.warning("Password field did not appear — may already be authenticated")

    log.info(f"Post-login URL: {page.url}")

async def export_workflow(page: Page) -> pathlib.Path:
    dashboard_title = page.get_by_text("Sum of Ftds and Sum of Registrations by Code, Date, and State", exact=True)
    await dashboard_title.wait_for(state="visible", timeout=15_000)
    await dashboard_title.hover()

    menu_button = page.locator('button[data-automation-id="analysis_visual_dropdown_menu_button"]')
    await menu_button.first.wait_for(state="visible", timeout=15_000)
    await menu_button.click()

    export_button = page.locator('li[data-automation-id="dashboard_visual_dropdown_export"]')
    await export_button.first.wait_for(state="visible", timeout=15_000)

    async with page.expect_download() as download_info:
        # Perform the action that initiates download
        await export_button.click()
        log.info("clicked download CSV, waiting for download")
    download = await download_info.value

    csv_download = CHROME_DOWNLOADS / download.suggested_filename
    log.info(f"saving to {csv_download}")
    await download.save_as(csv_download)    

    return csv_download

async def process_csv(csv_path: pathlib.Path) -> None:
    records = []
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            col = {k.strip().lower(): v.strip() for k, v in row.items()}
            try:
                records.append({
                    "date": col["date"].split()[0],
                    "code": col["code"],
                    "registrations": int(col["registrations"].replace(",", "")),
                    "ftds": int(col["ftds"].replace(",", "")),
                    "state": col["state"],
                })
            except (KeyError, ValueError) as e:
                log.warning(f"Skipping malformed row: {e}")

    output = pathlib.Path(__file__).parent / OUTPUT_FILE
    output.write_text(json.dumps(records, indent=0))
    log.info(f"Wrote {len(records)} records to {output}")

    # clean up csv files
    if CLEANUP_CSV_DOWNLOADS:
        pathlib.Path.unlink(csv_path)

async def main():
    CHROME_PROFILE.mkdir(exist_ok=True)
    CHROME_DOWNLOADS.mkdir(exist_ok=True)
    
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=CHROME_PROFILE,
            headless=False,
            handle_sighup=True,
            has_touch=False,
            accept_downloads=True,
            downloads_path=CHROME_DOWNLOADS
        )
        page = await context.new_page()

        try:
            log.info("Navigating to dashboard")
            await page.goto(DASHBOARD_URL, wait_until="domcontentloaded")
            await page.wait_for_load_state("networkidle", timeout=30_000)
            log.info(f"Landed on: {page.url}")

            if "signin" in page.url:
                log.info("Redirected to login page")
                await login(page)

            # sometimes need to close this  
            welcome_modal = page.locator('button[data-automation-id="welcome-modal-close-btn"]')
            try:
                await welcome_modal.wait_for(state="visible", timeout=10_000)
                await welcome_modal.click()
            except PlaywrightTimeoutError:
                log.info("no welcome modal")

            log.info("Waiting for dashboard to fully render")
            await page.wait_for_load_state("networkidle", timeout=30_000)
            await asyncio.sleep(5)
            
            # download our csv
            csv_path = await export_workflow(page)
        
            # process our csv to json
            await process_csv(csv_path)

        except Exception as e:
            log.error(f"Fatal error: {e}", exc_info=True)
            sys.exit(1)
        finally:
            await context.close()


if __name__ == "__main__":
    asyncio.run(main())
