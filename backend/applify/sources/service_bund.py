"""service.bund.de, jobs in the public sector, via the JSON export of the job search (F7c).

Checked 2026-12-09: since the relaunch (TYPO3, "GSB 11") the old RSS search is gone and
robots.txt disallows /stellenangebote; the search page links an export under /export
instead ("Job-Alarm" → feed links). `q` filters by term, the result is not paged or capped.
Items carry the full text, employer and the employer's town; the run prefilters by location.
"""

from datetime import datetime
from typing import Any

from applify.sources.ats import MIN_FULL_TEXT
from applify.sources.base import JobPosting, SearchQuery, SourceError
from applify.sources.html_text import html_to_text
from applify.sources.http import PoliteClient

EXPORT_URL = "https://service.bund.de/export/job.json"


def _date(value: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(value) if value else None
    except ValueError:
        return None


def parse_export(items: Any) -> list[JobPosting]:
    if not isinstance(items, list):
        raise SourceError("service.bund.de: unerwartetes Exportformat")
    postings = []
    for item in items:
        slug, url = item.get("slug"), item.get("detailUrl")
        if not slug or not url:
            continue
        description = html_to_text(item.get("description") or "")
        postings.append(
            JobPosting(
                source="service_bund",
                external_id=slug,
                url=url,
                title=(item.get("title") or "").strip(),
                company=(item.get("providerName") or "").strip(),
                location_raw=(item.get("providerCity") or "").strip(),
                country="de",
                description=description,
                has_full_text=len(description) >= MIN_FULL_TEXT,
                posted_at=_date(item.get("publicationDate")),
                raw={
                    "deadline": item.get("applicationDeadline"),
                    "website": item.get("website"),
                    **{
                        k: item.get(k)
                        for k in (
                            "reference",
                            "providerState",
                            "jobCategory",
                            "careerLevel",
                            "employmentType",
                            "workingTimeModel",
                        )
                    },
                },
            )
        )
    return postings


class ServiceBundSource:
    name = "service_bund"
    label = "service.bund.de"
    located = False

    def __init__(self, client: PoliteClient) -> None:
        self.client = client

    def search(self, query: SearchQuery) -> list[JobPosting]:
        return parse_export(self.client.get_json(EXPORT_URL, params={"q": query.term}))

    def complete(self, posting: JobPosting) -> JobPosting:
        return posting
