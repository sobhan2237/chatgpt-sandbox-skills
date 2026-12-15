#!/usr/bin/env python3
"""
Minimal REST service to extract text from PDF content at a given URL or local file path,
and to render individual PDF pages as images.
Supports HTTP(S) URLs and file://<absolute_path> URLs.
"""

import argparse
import concurrent.futures
import html
import json
import logging
import os
import sys
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

try:
    import fitz
except ImportError:
    print(
        "Error: PyMuPDF (fitz) library is not installed. Please install it with 'pip install PyMuPDF'.",
        file=sys.stderr,
    )
    sys.exit(1)

logger = logging.getLogger(__name__)

# Timeouts (seconds) for remote fetch and PDF parsing. Can override via env vars FILE_READER_FETCH_TIMEOUT, FILE_READER_PARSE_TIMEOUT
FETCH_TIMEOUT = int(
    os.getenv("PDF_READER_FETCH_TIMEOUT", "120")
)  # 120 seconds for remote fetch - because some PDFs can be large
PARSE_TIMEOUT = int(os.getenv("PDF_READER_PARSE_TIMEOUT", "10"))


class FileReaderHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        # Serve documentation page
        if self.path in ("/", "/index.html"):
            doc_path = os.path.join(os.path.dirname(__file__), "index.html")
            try:
                with open(doc_path, "rb") as f:
                    content = f.read()
            except FileNotFoundError:
                raise HTTPError(500, "Documentation page not found") from None
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content)
            return None

        # Image endpoint: query style (GET /image?url=<url>&page=<n>) or path style (GET /image/<url>?page=<n>)
        parsed_path = urlparse(self.path)
        if parsed_path.path == "/image" or parsed_path.path.startswith("/image/"):
            if parsed_path.path == "/image":
                qs = parse_qs(parsed_path.query)
                url = qs.get("url", [None])[0]
                page_str = qs.get("page", [None])[0]
            else:
                # path style: /image/<url>
                raw = parsed_path.path[len("/image/") :]
                url = unquote(raw)
                qs = parse_qs(parsed_path.query)
                page_str = qs.get("page", [None])[0]

            if not url:
                return self._send_error(400, 'Missing "url" parameter')
            if not page_str:
                return self._send_error(400, 'Missing "page" parameter')
            try:
                page_num = int(page_str)
            except ValueError:
                return self._send_error(400, 'Invalid "page" parameter, must be integer')

            try:
                pdf_bytes = self._fetch_pdf_bytes(url)
            except HTTPError as e:
                return self._send_error(e.code, e.message)
            except Exception as e:
                return self._send_error(500, f"Internal error: {e}")

            try:
                img_data = render_pdf_page(pdf_bytes, page_num)
            except HTTPError as e:
                return self._send_error(e.code, e.message)
            except Exception as e:
                return self._send_error(500, f"Internal error: {e}")

            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("URL-Source", url)
            self.end_headers()
            self.wfile.write(img_data)
            return None

        # treat path as URL to extract PDF text (or render HTML page for PDF)
        url = self.path.lstrip("/")
        if not url:
            return self._send_error(400, "Missing URL in request path")

        # try to fetch PDF bytes to detect PDF and extract metadata title
        try:
            text, pdf_bytes = self._fetch_and_parse(url)
        except HTTPError as e:
            return self._send_error(e.code, e.message)
        except Exception as e:
            logger.error(f"Encountered error while extracting bytes from {url=}: {e}")
            traceback.print_exc(file=sys.stderr)
            return self._send_error(500, f"Internal error: {e}")

        # render HTML page with PDF text and title from metadata or filename
        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            title = doc.metadata.get("title") or os.path.basename(urlparse(url).path)
        except Exception as e:
            logger.error(f"Encountered error while extracting title from PDF: {e}")
            title = os.path.basename(urlparse(url).path)

        html_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{html.escape(title)}</title>
</head>
<body>
  <pre>{html.escape(text)}</pre>
</body>
</html>
"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("URL-Source", url)
        self.end_headers()
        self.wfile.write(html_page.encode("utf-8"))
        return None

    def do_POST(self) -> None:
        self._send_error(404, "Not Found")
        return

    def _fetch_and_parse(self, url: str) -> tuple[str, bytes]:
        parsed = urlparse(url)
        scheme = parsed.scheme.lower()
        if scheme in ("http", "https"):
            return self._parse_remote_pdf(url)
        if scheme == "file":
            return self._parse_local_pdf(unquote(parsed.path))
        raise HTTPError(400, f"Unsupported URL scheme: {scheme}")

    def _parse_remote_pdf(self, url: str) -> tuple[str, bytes]:
        safe_url = url
        req = urllib.request.Request(safe_url, headers={"User-Agent": "python-file-reader"})
        with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as resp:
            content_type = resp.getheader("Content-Type", "")
            data = resp.read()
        if "application/pdf" not in content_type.lower() and not data.startswith(b"%PDF"):
            raise HTTPError(400, "URL did not return PDF content")
        return extract_text_from_pdf(data), data

    def _parse_local_pdf(self, path: str) -> tuple[str, bytes]:
        try:
            with open(path, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            raise HTTPError(404, f"File not found: {path}") from None
        if not data.startswith(b"%PDF"):
            raise HTTPError(400, "Local file is not valid PDF")
        return extract_text_from_pdf(data), data

    def _fetch_pdf_bytes(self, url: str) -> bytes:
        parsed = urlparse(url)
        scheme = parsed.scheme.lower()
        if scheme in ("http", "https"):
            req = urllib.request.Request(
                url, headers={"User-Agent": "python-file-reader"}
            )  # TODO (devashisht) - Change that
            with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as resp:
                content_type = resp.getheader("Content-Type", "")
                data = resp.read()
            if "application/pdf" not in content_type.lower() and not data.startswith(b"%PDF"):
                raise HTTPError(400, "URL did not return PDF content")
            return data
        if scheme == "file":
            path = unquote(parsed.path)
            try:
                with open(path, "rb") as f:
                    data = f.read()
            except FileNotFoundError:
                raise HTTPError(404, f"File not found: {path}") from None
            if not data.startswith(b"%PDF"):
                raise HTTPError(400, "Local file is not valid PDF")
            return data
        raise HTTPError(400, f"Unsupported URL scheme: {scheme}")

    def _send_error(self, code: int, message: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode("utf-8"))


class HTTPError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    def _extract() -> str:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        texts = []
        for page in doc:
            texts.append(page.get_text() or "")
        return "\n".join(texts)

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(_extract)
        try:
            return future.result(timeout=PARSE_TIMEOUT)
        except concurrent.futures.TimeoutError:
            future.cancel()
            raise HTTPError(504, f"PDF parsing timed out after {PARSE_TIMEOUT} seconds") from None


def render_pdf_page(pdf_bytes: bytes, page_num: int) -> bytes:
    """Renders a single PDF page to a PNG image and returns the image bytes."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    if not 1 <= page_num <= doc.page_count:
        raise HTTPError(400, f"Page number {page_num} out of range (1-{doc.page_count})")
    page = doc.load_page(page_num - 1)
    pix = page.get_pixmap()
    return pix.tobytes("png")


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), FileReaderHandler)
    print(f"Serving file-reader service on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="File Reader Service")
    parser.add_argument(
        "--host",
        default=os.getenv("PDF_READER_HOST", "127.0.0.1"),
        help="Host/IP to bind the server",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("PDF_READER_PORT", 8040)),
        help="Port to bind the server (env PDF_READER_PORT/PORT override)",
    )
    args = parser.parse_args()
    run(args.host, args.port)
