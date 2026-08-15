# solid-disco
Converts slides presentations in html to pdf

## Usage

```bash
python -m solid_disco /absolute/path/to/slides.html /absolute/path/to/slides.pdf
```

This converter uses a headless Chromium renderer (via Playwright) so slide
formatting, links, and visual resources are preserved in the generated PDF.
