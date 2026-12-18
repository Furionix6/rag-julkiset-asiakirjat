"""Download City of Helsinki decisions from paatokset.hel.fi as Markdown files.

The decision pages are public HTML (allowed by the site's robots.txt). The Ahjo API behind the site needs a key,
so this reads the pages instead. Requests are sequential with a delay to be polite to the city's servers.
"""

import argparse
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

BASE_URL = "https://paatokset.hel.fi"
USER_AGENT = "rag-julkiset-asiakirjat/0.1 (portfolio project)"
# Contact details of officials: personal data that answers don't need (data minimisation).
SKIPPED = {"Lisätiedot"}


@dataclass(frozen=True)
class Decision:
    url: str
    title: str
    diary_number: str | None
    meeting: str | None
    sections: list[tuple[str, str]]

    def to_markdown(self) -> str:
        lines = [f"# {self.title}", "", f"Lähde: {self.url}"]
        if self.meeting:
            lines.append(f"Kokous: {self.meeting}")
        if self.diary_number:
            lines.append(f"Diaarinumero: {self.diary_number}")
        for heading, body in self.sections:
            lines += ["", f"## {heading}", "", body]
        return "\n".join(lines) + "\n"


def _clean(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


def parse_decision_links(html: str) -> list[str]:
    """Absolute URLs of the decisions listed on a decision maker's decisions page, in page order."""
    soup = BeautifulSoup(html, "html.parser")
    urls: list[str] = []
    for link in soup.select(".card__title a.card__link[href]"):
        url = urljoin(BASE_URL, link["href"])
        if "/asia/" in url and url not in urls:
            urls.append(url)
    return urls


def parse_decision(html: str, url: str) -> Decision:
    soup = BeautifulSoup(html, "html.parser")

    title_el = soup.select_one("h1.issue__title")
    title = _clean(title_el.get_text()) if title_el else url
    diary_el = soup.select_one(".issue__diarynumber span")
    meeting_el = soup.select_one(".issue__meetings-select li.selected")

    container = soup.select_one(".issue-content__container")
    if container is None:
        raise ValueError(f"No decision content found on {url}")
    for noise in container.select(".issue__attachments, script, style"):
        noise.decompose()
    # Accordion headings are buttons inside <h3>; other buttons ("Sulje", "Avaa kaikki") are UI text.
    for button in container.select("button"):
        if not button.find_parent("h3"):
            button.decompose()

    sections: list[tuple[str, list[str]]] = []
    for element in container.find_all(["h3", "h4", "p", "li"]):
        if element.name == "h3":
            sections.append((_clean(element.get_text()), []))
        # Text inside a <p> or <li> is collected with its parent, not twice.
        elif sections and not element.find_parent(["p", "li"]):
            text = _clean(element.get_text(" "))
            if text:
                sections[-1][1].append(text)

    return Decision(
        url=url,
        title=title,
        diary_number=_clean(diary_el.get_text()) if diary_el else None,
        meeting=meeting_el.get("title") if meeting_el else None,
        sections=[(heading, "\n\n".join(parts)) for heading, parts in sections if parts and heading not in SKIPPED],
    )


def file_name(url: str) -> str:
    """Stable file name from the decision URL, e.g. hel-2026-016702-6fdd90bd.md."""
    parts = [p for p in url.rstrip("/").split("/asia/")[-1].split("/") if p]
    name = "-".join(parts[:-1] + [parts[-1][:8]]) if parts else "decision"
    return re.sub(r"[^a-z0-9-]", "", name.lower()) + ".md"


def list_decisions(client: httpx.Client, decision_maker: str, limit: int, delay: float) -> list[str]:
    urls: list[str] = []
    page = 0
    while len(urls) < limit:
        listing = client.get(f"{BASE_URL}/fi/paattajat/{decision_maker}/paatokset", params={"page": page})
        listing.raise_for_status()
        new = [u for u in parse_decision_links(listing.text) if u not in urls]
        if not new:
            break
        urls += new
        page += 1
        time.sleep(delay)
    return urls[:limit]


def read_url_list(path: Path) -> list[str]:
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def download(urls: list[str] | None, decision_maker: str, limit: int, out_dir: Path, delay: float) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved = 0
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30, follow_redirects=True) as client:
        if urls is None:
            urls = list_decisions(client, decision_maker, limit, delay)

        for url in urls:
            target = out_dir / file_name(url)
            if target.exists():
                continue
            response = client.get(url)
            response.raise_for_status()
            try:
                decision = parse_decision(response.text, url)
            except ValueError as error:
                print(f"Skipped: {error}", file=sys.stderr)
                continue
            if decision.sections:
                target.write_text(decision.to_markdown(), encoding="utf-8")
                saved += 1
                print(f"Saved {target.name}: {decision.title}")
            time.sleep(delay)
    return saved


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download City of Helsinki decisions from paatokset.hel.fi.")
    parser.add_argument(
        "--decision-maker",
        default="kaupunginhallitus",
        help="slug from the paatokset.hel.fi URL, e.g. kaupunginhallitus or kaupunginvaltuusto",
    )
    parser.add_argument("--limit", type=int, default=40, help="number of newest decisions to fetch")
    parser.add_argument(
        "--urls",
        type=Path,
        help="file with one decision URL per line; fetches exactly these instead of the newest ones (reproducible)",
    )
    parser.add_argument("--out", type=Path, default=Path("data/raw/helsinki"))
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between requests")
    args = parser.parse_args(argv)

    out_dir = args.out / args.decision_maker
    urls = read_url_list(args.urls) if args.urls else None
    saved = download(urls, args.decision_maker, args.limit, out_dir, args.delay)
    print(f"Saved {saved} new decisions under {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
