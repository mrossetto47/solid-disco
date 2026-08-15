import argparse
import asyncio
from pathlib import Path


def convert_html_to_pdf(input_html: Path | str, output_pdf: Path | str, timeout_ms: int = 30_000) -> None:
    source = Path(input_html).expanduser().resolve()
    target = Path(output_pdf).expanduser().resolve()

    if not source.is_file():
        raise FileNotFoundError(f"Input HTML file does not exist: {source}")

    target.parent.mkdir(parents=True, exist_ok=True)

    try:
        from playwright.async_api import async_playwright
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Playwright is required. Install dependencies and run "
            "'playwright install chromium'."
        ) from exc

    async def _run() -> None:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch()
            try:
                page = await browser.new_page()
                await page.goto(source.as_uri(), wait_until="networkidle", timeout=timeout_ms)
                await page.pdf(
                    path=str(target),
                    print_background=True,
                    prefer_css_page_size=True,
                )
            finally:
                await browser.close()

    asyncio.run(_run())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert an HTML slide presentation into a PDF while preserving styling and links."
    )
    parser.add_argument("input_html", help="Absolute path to the source HTML file")
    parser.add_argument("output_pdf", help="Absolute path to the output PDF file")
    parser.add_argument(
        "--timeout-ms",
        type=int,
        default=30_000,
        help="Navigation timeout in milliseconds (default: 30000)",
    )
    args = parser.parse_args(argv)

    convert_html_to_pdf(args.input_html, args.output_pdf, timeout_ms=args.timeout_ms)
    return 0
