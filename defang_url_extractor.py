#!/usr/bin/env python3
"""
Extract URLs from text or email files, defang them, and optionally remove trusted domains.
"""

from __future__ import annotations

import argparse
import re
import sys
from email import policy
from email.parser import BytesParser
from pathlib import Path
from urllib.parse import urlsplit


URL_PATTERN = re.compile(
    r"""(?ix)
    \b
    (?:
        (?:https?|ftp)://[^\s<>"')\]}]+
        |
        www\.[^\s<>"')\]}]+
    )
    """
)

TRAILING_PUNCTUATION = ".,;:!?)]}'\""


def read_whitelist(path: Path | None) -> set[str]:
    if not path:
        return set()
    if not path.exists():
        raise FileNotFoundError(f"Whitelist file not found: {path}")

    trusted = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        item = line.strip().lower()
        if item and not item.startswith("#"):
            trusted.add(item)
    return trusted


def read_input_text(input_path: Path | None, is_email: bool) -> str:
    if input_path is None:
        return sys.stdin.read()

    if is_email:
        return extract_email_text(input_path)

    return input_path.read_text(encoding="utf-8", errors="replace")


def extract_email_text(path: Path) -> str:
    with path.open("rb") as file:
        message = BytesParser(policy=policy.default).parse(file)

    parts: list[str] = []
    if message.is_multipart():
        for part in message.walk():
            if part.get_content_type() in {"text/plain", "text/html"}:
                content = part.get_content()
                if isinstance(content, str):
                    parts.append(content)
    else:
        content = message.get_content()
        if isinstance(content, str):
            parts.append(content)

    return "\n".join(parts)


def clean_url(url: str) -> str:
    return url.rstrip(TRAILING_PUNCTUATION)


def extract_urls(text: str) -> list[str]:
    seen = set()
    urls: list[str] = []

    for match in URL_PATTERN.findall(text):
        url = clean_url(match)
        if url not in seen:
            seen.add(url)
            urls.append(url)

    return urls


def hostname_for(url: str) -> str:
    parsed = urlsplit(url if "://" in url else f"http://{url}")
    host = parsed.hostname or ""
    return host.lower().removeprefix("www.")


def is_whitelisted(url: str, whitelist: set[str]) -> bool:
    host = hostname_for(url)
    return any(host == item or host.endswith(f".{item}") for item in whitelist)


def defang_url(url: str) -> str:
    safe_url = url
    safe_url = re.sub(r"(?i)^http://", "hxxp[://]", safe_url)
    safe_url = re.sub(r"(?i)^https://", "hxxps[://]", safe_url)
    safe_url = re.sub(r"(?i)^ftp://", "fxp[://]", safe_url)
    safe_url = re.sub(r"(?i)^www\.", "www[.]", safe_url)
    return safe_url.replace(".", "[.]")


def format_results(urls: list[str], include_original: bool) -> str:
    if not urls:
        return "No URLs found."

    lines = []
    for url in urls:
        defanged = defang_url(url)
        if include_original:
            lines.append(f"{defanged}\t(original: {url})")
        else:
            lines.append(defanged)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract and defang URLs from raw text or email files."
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        help="Text or .eml file to inspect. If omitted, input is read from stdin.",
    )
    parser.add_argument(
        "-e",
        "--email",
        action="store_true",
        help="Parse the input file as an email message.",
    )
    parser.add_argument(
        "-w",
        "--whitelist",
        type=Path,
        default=Path("whitelist.txt"),
        help="Trusted domains file. Defaults to whitelist.txt.",
    )
    parser.add_argument(
        "--no-whitelist",
        action="store_true",
        help="Do not filter trusted domains.",
    )
    parser.add_argument(
        "--show-original",
        action="store_true",
        help="Print the original URL next to each defanged URL.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write results to a file instead of printing them.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        text = read_input_text(args.input, args.email)
        whitelist = set() if args.no_whitelist else read_whitelist(args.whitelist)
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    urls = extract_urls(text)
    if whitelist:
        urls = [url for url in urls if not is_whitelisted(url, whitelist)]

    output = format_results(urls, args.show_original)

    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
