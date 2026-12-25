"""Local research API server (stdlib only).

Run: python -m kisanrakshak.server --model eval/outputs/phase9/models/softmax_linear.json
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from . import __version__
from .features import InvalidImageError, validate_image_bytes
from .inference import predict_image
from .models import load_model

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MAX_REQUEST_BYTES = 16 * 1024 * 1024


def _decode_image(value: str) -> bytes:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Request must include image_base64 or image_data_url.")
    encoded = value.strip()
    if encoded.startswith("data:"):
        if "," not in encoded:
            raise ValueError("Malformed image data URL.")
        header, encoded = encoded.split(",", 1)
        if ";base64" not in header:
            raise ValueError("Image data URL must be base64 encoded.")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("image_base64 is not valid base64.") from exc
    return data


def make_handler(model, report_path: Path, default_threshold: float):
    class ResearchHandler(BaseHTTPRequestHandler):
        server_version = "KisanRakshakResearch/" + __version__
        protocol_version = "HTTP/1.1"

        def log_message(self, format, *args):  # noqa: A002
            if self.path.startswith("/health"):
                return
            sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))

        def _cors(self):
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

        def _send(self, status: int, body: bytes, content_type: str):
            self.send_response(status)
            self._cors()
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, payload: dict):
            self._send(status, json.dumps(payload).encode("utf-8"), "application/json; charset=utf-8")

        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/health":
                self._json(
                    200,
                    {
                        "status": "ok",
                        "engine_version": __version__,
                        "model": model.model_type,
                        "classes": model.classes_,
                        "temperature": model.temperature_,
                        "default_threshold": default_threshold,
                        "report_available": report_path.is_file(),
                    },
                )
                return
            if path == "/api/report":
                if not report_path.is_file():
                    self._json(404, {"error": "No generated report found. Run the evaluation CLI first."})
                    return
                try:
                    payload = json.loads(report_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    self._json(500, {"error": f"Could not read report: {exc}"})
                    return
                self._json(200, payload)
                return
            if path == "/":
                self._json(
                    200,
                    {
                        "name": "KisanRakshak Research API",
                        "endpoints": ["GET /health", "GET /api/report", "POST /api/predict"],
                        "note": "Local-only research API. Predictions are decision-support outputs, not confirmed diagnoses.",
                    },
                )
                return
            self._json(404, {"error": "Not found."})

        def do_POST(self):
            path = urlparse(self.path).path
            if path not in {"/api/predict", "/api/explain"}:
                self._json(404, {"error": "Not found."})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._json(400, {"error": "Invalid Content-Length."})
                return
            if length <= 0:
                self._json(400, {"error": "Empty request body."})
                return
            if length > MAX_REQUEST_BYTES:
                self._json(413, {"error": "Request is too large. Use an image under 12 MB."})
                return
            raw = self.rfile.read(length)
            try:
                body = json.loads(raw.decode("utf-8"))
                if not isinstance(body, dict):
                    raise ValueError("Request body must be a JSON object.")
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
                self._json(400, {"error": f"Invalid JSON body: {exc}"})
                return

            try:
                image_value = body.get("image_data_url") or body.get("image_base64")
                data = _decode_image(image_value)
                image = validate_image_bytes(data)
                threshold = body.get("threshold", default_threshold)
                try:
                    threshold_value = float(threshold)
                except (TypeError, ValueError) as exc:
                    raise ValueError("threshold must be a number between 0 and 1.") from exc
                if not 0.0 <= threshold_value <= 1.0:
                    raise ValueError("threshold must be between 0 and 1.")
                explain = bool(body.get("explain", False)) or path == "/api/explain"
                grid = body.get("grid", 8)
                try:
                    grid_value = int(grid)
                except (TypeError, ValueError) as exc:
                    raise ValueError("grid must be an integer between 2 and 16.") from exc
                if not 2 <= grid_value <= 16:
                    raise ValueError("grid must be between 2 and 16.")
                result = predict_image(
                    model,
                    image,
                    threshold=threshold_value,
                    explain=explain,
                    grid=grid_value,
                )
            except InvalidImageError as exc:
                self._json(400, {"error": str(exc)})
                return
            except ValueError as exc:
                self._json(400, {"error": str(exc)})
                return
            except Exception as exc:
                self._json(500, {"error": f"Prediction failed: {type(exc).__name__}"})
                return
            self._json(200, result)

    return ResearchHandler


def serve(
    model_path: str | Path,
    host: str = "127.0.0.1",
    port: int = 8765,
    threshold: float = 0.6,
    report_path: str | Path | None = None,
):
    model_file = Path(model_path)
    if not model_file.is_file():
        raise FileNotFoundError(f"Model artifact not found: {model_file}")
    if not 0.0 <= float(threshold) <= 1.0:
        raise ValueError("threshold must be between 0 and 1.")
    model = load_model(model_file)
    report_file = Path(report_path) if report_path else (PROJECT_ROOT / "public" / "research" / "report.json")
    handler = make_handler(model, report_file, float(threshold))
    server = ThreadingHTTPServer((host, int(port)), handler)
    return server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the local KisanRakshak research API.")
    parser.add_argument(
        "--model",
        default="eval/outputs/phase9/models/softmax_linear.json",
        help="Path to a saved model JSON artifact.",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--threshold", type=float, default=0.6)
    parser.add_argument("--report", default="public/research/report.json")
    args = parser.parse_args(argv)

    model_path = Path(args.model)
    if not model_path.is_absolute():
        model_path = PROJECT_ROOT / model_path
    report_path = Path(args.report)
    if not report_path.is_absolute():
        report_path = PROJECT_ROOT / report_path
    try:
        server = serve(model_path, args.host, args.port, args.threshold, report_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Server error: {exc}", file=sys.stderr)
        if not model_path.is_file():
            print("Run the evaluation CLI first: python -m kisanrakshak.evaluate --config configs/evaluation.yaml", file=sys.stderr)
        return 2

    print(f"KisanRakshak Research API: http://{args.host}:{server.server_port}", flush=True)
    print("Endpoints: GET /health, GET /api/report, POST /api/predict, POST /api/explain", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
