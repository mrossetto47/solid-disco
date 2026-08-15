import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from solid_disco.converter import convert_html_to_pdf


class ConvertHtmlToPdfTests(unittest.TestCase):
    def test_raises_when_input_does_not_exist(self) -> None:
        with self.assertRaises(FileNotFoundError):
            convert_html_to_pdf("/tmp/does-not-exist.html", "/tmp/out.pdf")

    def test_uses_file_url_and_pdf_options(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            html_path = tmp_path / "slides.html"
            output_path = tmp_path / "slides.pdf"
            html_path.write_text(
                "<html><body><h1>Slides</h1><a href='https://example.com'>link</a></body></html>",
                encoding="utf-8",
            )

            page = types.SimpleNamespace(
                goto=AsyncMock(),
                pdf=AsyncMock(),
            )
            browser = types.SimpleNamespace(
                new_page=AsyncMock(return_value=page),
                close=AsyncMock(),
            )
            chromium = types.SimpleNamespace(
                launch=AsyncMock(return_value=browser),
            )
            playwright_obj = types.SimpleNamespace(chromium=chromium)

            class _PlaywrightContext:
                async def __aenter__(self):
                    return playwright_obj

                async def __aexit__(self, exc_type, exc, tb):
                    return False

            fake_module = types.ModuleType("playwright.async_api")
            fake_module.async_playwright = lambda: _PlaywrightContext()

            with patch.dict("sys.modules", {"playwright.async_api": fake_module}):
                convert_html_to_pdf(html_path, output_path)

            page.goto.assert_awaited_once()
            goto_call = page.goto.await_args
            self.assertEqual(goto_call.args[0], html_path.resolve().as_uri())
            self.assertEqual(goto_call.kwargs["wait_until"], "networkidle")

            page.pdf.assert_awaited_once_with(
                path=str(output_path.resolve()),
                print_background=True,
                prefer_css_page_size=True,
            )


if __name__ == "__main__":
    unittest.main()
