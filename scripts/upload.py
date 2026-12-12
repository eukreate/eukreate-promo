#!/usr/bin/env python3
"""Send a local recording to EuKreate Promo, or save a released promo's ZIP.

Promo spec §11.7: a recording never passes through a chat. The assistant asks Promo for an
upload address (the MCP tool ``upload_start``), and this script sends the file through it in
Promo's resumable parts:

    upload.py send <upload address> <file>
    upload.py download <download link> <folder>

``send`` reads the upload's state first and resumes from what Promo already holds, sends each
part in order (8 MB unless the upload says otherwise), retries a dropped part with backoff,
and completes the upload once every byte has arrived. ``download`` saves the ZIP of a release
(the MCP tool ``download_link``) to a folder, never over an existing file.

Each command prints one line per step and ends with one JSON line: ``{"ok": true, ...}`` or
``{"ok": false, "code": ..., "message": ...}``; the exit status is 0 or 1.

Python's standard library only (3.10 or later). It holds no secret: an address is the only
credential, and it opens one upload's parts for an hour.
"""

from __future__ import annotations

import argparse
import contextlib
import http.client
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, BinaryIO, NoReturn

VERSION = "0.1.1"
USER_AGENT = f"eukreate-promo-plugin/{VERSION}"
SUFFIXES = (".mp4", ".m4v", ".mov")
MAX_BYTES = 2 * 1024**3
RETRIES = 5
TIMEOUT = 120.0
MAX_WAIT = 300.0
CHUNK = 1024 * 1024
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")

NEW_ADDRESS = "Ask your assistant for a new upload address, then run this again."
NEW_LINK = "Ask your assistant for a new download link."


BUNDLES = (
    "/etc/ssl/cert.pem",  # macOS, the BSDs
    "/etc/ssl/certs/ca-certificates.crt",  # Debian, Ubuntu, Alpine
    "/etc/pki/tls/certs/ca-bundle.crt",  # Fedora, RHEL
)
"""Where computers keep the certificates they trust, for a Python that brought none."""

CERTIFICATE = (
    "Python on this computer can't check Promo's certificate, so nothing was sent and the "
    "link wasn't used. On a Mac, open your Python folder in Applications and run "
    "'Install Certificates.command', then run the same command again."
)

_CONTEXT: ssl.SSLContext | None = None


def tls() -> ssl.SSLContext:
    """Python's own trust, or the computer's when Python has none (python.org on a Mac)."""
    global _CONTEXT
    if _CONTEXT is None:
        context = ssl.create_default_context()
        if not context.cert_store_stats().get("x509_ca") and not os.environ.get("SSL_CERT_FILE"):
            for bundle in BUNDLES:
                if os.path.isfile(bundle):
                    context = ssl.create_default_context(cafile=bundle)
                    break
        _CONTEXT = context
    return _CONTEXT


def untrusted(exc: BaseException) -> bool:
    """Whether a connection failed because the certificate couldn't be checked."""
    reason = getattr(exc, "reason", exc)
    return isinstance(reason, ssl.SSLCertVerificationError) or isinstance(
        exc, ssl.SSLCertVerificationError
    )


class Failure(Exception):
    """A reason to stop, with the code and message printed on the final line."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class Transient(Exception):
    """A failure worth retrying: a dropped connection, a busy or failing server."""

    def __init__(self, reason: str, wait: float | None = None) -> None:
        super().__init__(reason)
        self.reason = reason
        self.wait = wait


def emit(line: str) -> None:
    print(line, flush=True)


def finish(result: dict[str, Any]) -> int:
    print(json.dumps(result), flush=True)
    return 0 if result.get("ok") else 1


# --- HTTP --------------------------------------------------------------------------------


def check_url(url: str, what: str) -> str:
    """An https address, or plain http only on this machine (for local testing)."""
    parts = urllib.parse.urlsplit(url)
    local = parts.hostname in LOCAL_HOSTS
    if not parts.hostname or (parts.scheme != "https" and not (parts.scheme == "http" and local)):
        raise Failure(
            "BAD_ADDRESS", f"That {what} doesn't look right: it must start with https://."
        )
    return url.rstrip("/")


def error_of(status: int, body: bytes) -> tuple[str, str]:
    """The code and message of an error answer ({"detail": {"code", "message"}})."""
    code, message = f"HTTP_{status}", f"Promo answered {status}."
    try:
        detail = json.loads(body.decode("utf-8")).get("detail")
    except (ValueError, UnicodeDecodeError, AttributeError):
        return code, message
    if isinstance(detail, dict):
        code = str(detail.get("code") or code)
        message = str(detail.get("message") or message)
    elif isinstance(detail, str) and detail:
        message = detail
    return code, message


def retry_after(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, min(float(value), MAX_WAIT))
    except ValueError:
        return None


def call(
    method: str, url: str, body: bytes | None = None, timeout: float = TIMEOUT
) -> dict[str, Any]:
    """One request; a JSON answer, a Failure, or a Transient to retry."""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/octet-stream"
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=tls()) as answer:
            raw = answer.read()
    except urllib.error.HTTPError as exc:
        raw = exc.read() if exc.fp is not None else b""
        if exc.code == 429 or exc.code >= 500:
            raise Transient(
                f"Promo answered {exc.code}", retry_after(exc.headers.get("Retry-After"))
            ) from exc
        code, message = error_of(exc.code, raw)
        if exc.code == 404 and code in ("EXPIRED", "HTTP_404"):
            raise Failure("EXPIRED", f"This upload address has expired. {NEW_ADDRESS}") from exc
        raise Failure(code, message) from exc
    except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:
        if untrusted(exc):
            raise Failure("CERTIFICATE", CERTIFICATE) from exc
        raise Transient(f"the connection dropped ({type(exc).__name__})") from exc
    try:
        value = json.loads(raw.decode("utf-8")) if raw else {}
    except (ValueError, UnicodeDecodeError) as exc:
        raise Transient("Promo's answer was cut short") from exc
    if not isinstance(value, dict):
        raise Failure("BAD_ANSWER", "Promo's answer wasn't what this script expects.")
    return value


def with_retries(
    action: Callable[[], dict[str, Any]],
    what: str,
    retries: int,
    backoff: float,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Run ``action``; on a Transient wait (Retry-After, else backoff doubling) and retry."""
    attempt = 0
    while True:
        try:
            return action()
        except Transient as exc:
            attempt += 1
            if attempt > retries:
                raise Failure(
                    "NETWORK",
                    f"Couldn't {what} after {retries} retries: {exc.reason}. "
                    "Run the same command again to carry on from where it stopped.",
                ) from exc
            wait = exc.wait if exc.wait is not None else backoff * (2 ** (attempt - 1))
            emit(f"{what}: {exc.reason}; retry {attempt} of {retries} in {wait:g} s")
            sleep(wait)


# --- send --------------------------------------------------------------------------------


def check_file(path: Path) -> int:
    if not path.is_file():
        raise Failure("NO_FILE", f"There is no file at {path}.")
    if path.suffix.lower() not in SUFFIXES:
        raise Failure("NOT_A_VIDEO", "Promo takes .mp4, .m4v or .mov recordings.")
    size = path.stat().st_size
    if size == 0:
        raise Failure("EMPTY_FILE", "That file is empty.")
    if size > MAX_BYTES:
        raise Failure("TOO_LARGE", "Videos can be up to 2 GB.")
    return size


def read_part(handle: BinaryIO, offset: int, length: int) -> bytes:
    handle.seek(offset)
    data = handle.read(length)
    if len(data) != length:
        raise Failure("FILE_CHANGED", "The file changed while it was being sent.")
    return data


def send(
    address: str,
    path: Path,
    retries: int = RETRIES,
    backoff: float = 2.0,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    base = check_url(address, "upload address")
    size = check_file(path)

    def status() -> dict[str, Any]:
        return with_retries(lambda: call("GET", base), "read the upload", retries, backoff, sleep)

    state = status()
    if int(state.get("size", -1)) != size:
        raise Failure(
            "SIZE_MISMATCH",
            f"This upload was started for a file of {state.get('size')} bytes, but {path.name} "
            f"is {size} bytes. Check it is the same recording, or ask your assistant for a new "
            "upload address for this file.",
        )
    if state.get("state") not in ("open", "complete", "done"):
        raise Failure("UPLOAD_CLOSED", f"This upload is {state.get('state')}. {NEW_ADDRESS}")
    part_size = int(state["part_size"])
    parts = (size + part_size - 1) // part_size
    if state.get("state") == "open":
        received = int(state.get("received", 0))
        if received:
            emit(f"resuming: Promo already has {received} of {size} bytes")
        with path.open("rb") as handle:
            while received < size:
                number = received // part_size
                offset = number * part_size
                data = read_part(handle, offset, min(part_size, size - offset))

                def put(number: int = number, data: bytes = data) -> dict[str, Any]:
                    return call("PUT", f"{base}/parts/{number}", data)

                try:
                    state = with_retries(put, f"send part {number + 1}", retries, backoff, sleep)
                except Failure as exc:
                    if exc.code != "PART_OUT_OF_ORDER":
                        raise
                    state = status()  # another copy moved on: carry on from Promo's count
                received = int(state.get("received", received))
                percent = received * 100 // size
                emit(f"part {number + 1} of {parts} sent: {received} of {size} bytes ({percent}%)")
    emit("completing the upload")
    project = with_retries(
        lambda: call("POST", f"{base}/complete", b""),
        "complete the upload",
        retries,
        backoff,
        sleep,
    )
    result: dict[str, Any] = {"ok": True, "upload_id": state.get("upload_id"), "bytes": size}
    if isinstance(project.get("project_id"), str):
        result["project_id"] = project["project_id"]
    return result


# --- download ----------------------------------------------------------------------------


def filename_of(disposition: str | None) -> str:
    """A plain file name in this folder: the answer's own, else promo.zip."""
    name = ""
    if disposition:
        found = re.search(r"filename\*=(?:UTF-8'')?([^;]+)|filename=\"?([^\";]+)\"?", disposition)
        if found:
            name = urllib.parse.unquote((found.group(1) or found.group(2) or "").strip())
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", os.path.basename(name.replace("\\", "/"))).strip(" .")
    if not name:
        name = "promo.zip"
    if not name.lower().endswith(".zip"):
        name += ".zip"
    return name


def new_file(folder: Path, name: str) -> tuple[Path, BinaryIO]:
    """Open a file that did not exist: ``name``, else ``name-1``, ``name-2``, ..."""
    stem, suffix = os.path.splitext(name)
    for n in range(10_000):
        target = folder / (name if n == 0 else f"{stem}-{n}{suffix}")
        try:
            return target, target.open("xb")
        except FileExistsError:
            continue
    raise Failure("NO_NAME", f"Couldn't find a free file name in {folder}.")


def download(link: str, folder: Path, timeout: float = TIMEOUT) -> dict[str, Any]:
    url = check_url(link, "download link")
    if folder.exists() and not folder.is_dir():
        raise Failure("NOT_A_FOLDER", f"{folder} is a file, not a folder.")
    folder.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    emit("downloading")
    try:
        answer = urllib.request.urlopen(request, timeout=timeout, context=tls())
    except urllib.error.HTTPError as exc:
        code, message = error_of(exc.code, exc.read() if exc.fp is not None else b"")
        if exc.code in (404, 410):
            raise Failure(
                code if code != f"HTTP_{exc.code}" else "EXPIRED",
                f"This download link has expired or was used already. {NEW_LINK}",
            ) from exc
        raise Failure(code, message) from exc
    except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:
        if untrusted(exc):
            raise Failure("CERTIFICATE", CERTIFICATE) from exc
        reason = getattr(exc, "reason", None) or type(exc).__name__
        raise Failure("NETWORK", f"The download didn't start ({reason}). {NEW_LINK}") from exc
    with answer:
        target, handle = new_file(folder, filename_of(answer.headers.get("Content-Disposition")))
        written = 0
        try:
            with handle:
                while chunk := answer.read(CHUNK):
                    handle.write(chunk)
                    written += len(chunk)
            expected = answer.headers.get("Content-Length")
            if expected is not None and int(expected) != written:
                raise Failure("SHORT_DOWNLOAD", f"The download stopped early. {NEW_LINK}")
        except (Failure, OSError, http.client.HTTPException) as exc:
            with contextlib.suppress(OSError):
                target.unlink()
            if isinstance(exc, Failure):
                raise
            raise Failure("NETWORK", f"The download stopped early. {NEW_LINK}") from exc
    emit(f"saved {written} bytes to {target}")
    return {"ok": True, "path": str(target), "bytes": written}


# --- command line ------------------------------------------------------------------------


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        print(json.dumps({"ok": False, "code": "USAGE", "message": message}), flush=True)
        raise SystemExit(1)


def parser() -> argparse.ArgumentParser:
    root = Parser(prog="upload.py", description=__doc__.split("\n\n")[0] if __doc__ else None)
    root.add_argument("--version", action="version", version=VERSION)
    commands = root.add_subparsers(dest="command", required=True, parser_class=Parser)
    up = commands.add_parser("send", help="send a recording through an upload address")
    up.add_argument("address", help="the upload address from upload_start (upload.address)")
    up.add_argument("file", type=Path, help="the recording: .mp4, .m4v or .mov, up to 2 GB")
    up.add_argument("--retries", type=int, default=RETRIES, help="retries per part (default 5)")
    up.add_argument(
        "--backoff",
        type=float,
        default=2.0,
        help="seconds before the first retry, doubling after (default 2)",
    )
    down = commands.add_parser("download", help="save a released promo's ZIP")
    down.add_argument("link", help="the download link from download_link (15 minutes, one use)")
    down.add_argument("folder", type=Path, help="the folder to save it in (made if missing)")
    return root


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "send":
            result = send(
                args.address, args.file.expanduser(), max(0, args.retries), max(0.0, args.backoff)
            )
        else:
            result = download(args.link, args.folder.expanduser())
    except Failure as exc:
        result = {"ok": False, "code": exc.code, "message": exc.message}
    except KeyboardInterrupt:
        result = {
            "ok": False,
            "code": "STOPPED",
            "message": "Stopped. Run the same command again to carry on.",
        }
    return finish(result)


if __name__ == "__main__":
    sys.exit(main())
