from __future__ import annotations
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable, List, Optional
import re
from urllib.parse import urlparse

from pydantic import BaseModel, Field
from scrapy import Request, Spider
from scrapy_spider_metadata import Args
from scrapy_zyte_api import Request as ZyteRequest

from sports_project.items import EventItem, StandingItem


# ---------- Parameters exposed in Scrapy Cloud ----------
class Provider(str, Enum):
    sidearm = "sidearm"
    maxpreps = "maxpreps"
    both = "both"

class SportsParams(BaseModel):
    urls: List[str] = Field(
        default_factory=list,
        json_schema_extra={"widget": "textarea", "placeholder": "One URL per line"},
    )
    season: Optional[str] = Field(default=None, json_schema_extra={"placeholder": "2024-25 (optional)"})
    include_past: bool = False
    provider: Provider = Provider.both


class SportsSpider(Args[SportsParams], Spider):
    """
    Template spider for schedules & standings from Sidearm Sports and MaxPreps.
    Marked as template so Scrapy Cloud can create virtual spiders with parameters.
    """
    name = "sports_template"
    metadata = {
        "title": "Sports Schedules & Standings",
        "description": "Extract schedules & standings from Sidearm Sports and MaxPreps team pages.",
        "template": True,
    }

    custom_settings = {"ZYTE_API_ENABLED": True, "DOWNLOAD_TIMEOUT": 120}

    # entry
    def start_requests(self) -> Iterable[Request]:
        for raw in self.args.urls:
            url = raw.strip()
            if not url:
                continue
            host = urlparse(url).netloc.lower()
            if "maxpreps.com" in host and self.args.provider not in (Provider.maxpreps, Provider.both):
                continue
            if ("maxpreps.com" not in host) and self.args.provider not in (Provider.sidearm, Provider.both):
                continue
            yield ZyteRequest(url, callback=self.route_parse, meta={"zyte_api_automatic": True, "source_url": url})

    # router
    def route_parse(self, response):
        url = response.meta.get("source_url", response.url)
        host = urlparse(url).netloc.lower()
        if "maxpreps.com" in host:
            yield from self.parse_maxpreps(response)
        else:
            yield from self.parse_sidearm(response)

    # helpers
    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _normalize_home_away(self, text: str) -> str:
        t = (text or "").strip().lower()
        if "neutral" in t:
            return "neutral"
        if t.startswith("@") or t.startswith("at "):
            return "away"
        return "home"

    def _result_from_scores(self, ours: Optional[int], opp: Optional[int]) -> str:
        if ours is None or opp is None:
            return "NA"
        if ours > opp:
            return "win"
        if ours < opp:
            return "loss"
        return "draw"

    def _to_int(self, s: Optional[str]) -> Optional[int]:
        if not s:
            return None
        m = re.search(r"\d+", s)
        return int(m.group()) if m else None

    # ----------- MaxPreps schedule parsing -----------
    def parse_maxpreps(self, response):
        url = response.meta.get("source_url", response.url)
        last_seen = self._now()

        team_name = response.css("h1::text, .TeamHeader__Name::text").get()
        sport = response.css("[data-qa='sport-breadcrumb']::text, .Breadcrumbs a::text").get()
        rows = response.css("[data-qa='game-card'], .GameCard, .Schedule__GameRow")

        for r in rows:
            date_text = r.css("[data-qa='game-date']::text, .GameCard__Date::text, time::attr(datetime), time::text").get()
            opp = r.css("[data-qa='opponent-name']::text, .GameCard__Opponent::text, a[href*='/team/']::text").get()
            location_hint = r.css("[data-qa='location']::text, .GameCard__Location::text, .location::text").get() or ""
            status = (r.css("[data-qa='status']::text, .status::text").get() or "").strip().lower()

            score_text = r.css("[data-qa='score']::text, .GameCard__Score::text").get() or ""
            our_score, opp_score = None, None
            m = re.search(r"(\d+)\s*[-–]\s*(\d+)", score_text)
            if m:
                our_score, opp_score = int(m.group(1)), int(m.group(2))

            result = self._result_from_scores(our_score, opp_score)

            yield EventItem(
                team=(team_name or "").strip(),
                opponent=(opp or "").strip(),
                sport=(sport or "").strip(),
                season=self.args.season,
                game_date=(date_text or "").strip(),
                game_time=None,
                home_away=self._normalize_home_away(location_hint),
                location=None,
                city_state=None,
                status=status or ("final" if our_score is not None else "scheduled"),
                result=result,
                score_team=our_score,
                score_opponent=opp_score,
                conference_game=False,
                source_url=url,
                source_system="maxpreps",
                game_id=None,
                last_seen_utc=last_seen,
            )

    # ----------- Sidearm schedule + simple standings -----------
    def parse_sidearm(self, response):
        url = response.meta.get("source_url", response.url)
        last_seen = self._now()

        team_name = response.css("h1::text, .sidearm-schedule-title::text, .team-title::text").get()
        sport = response.css("nav.breadcrumb a::text, .breadcrumb a::text").get()
        schedule_rows = response.css("table tr, .schedule_list_item, .sidearm-schedule-event")

        for r in schedule_rows:
            date_text = (r.css("time::attr(datetime)").get() or
                         r.css("time::text").get() or
                         r.css(".date::text").get() or "")
            opp = r.css(".opponent a::text, .opponent::text, .opponent-name::text, [data-opp]::attr(data-opp)").get()
            loc = r.css(".location::text, .place::text, [data-location]::attr(data-location)").get()
            time_text = r.css(".time::text").get()
            result_text = r.css(".result::text, .final::text, .score::text").get() or ""

            our_score, opp_score = None, None
            m = re.search(r"(\d+)\s*[-–]\s*(\d+)", result_text)
            if m:
                our_score, opp_score = int(m.group(1)), int(m.group(2))

            status = "final" if our_score is not None else "scheduled"
            result = self._result_from_scores(our_score, opp_score)

            yield EventItem(
                team=(team_name or "").strip(),
                opponent=(opp or "").strip(),
                sport=(sport or "").strip(),
                season=self.args.season,
                game_date=(date_text or "").strip(),
                game_time=(time_text or "").strip() or None,
                home_away="home" if (loc or "").strip().lower().startswith(("home", "vs")) else
                          "away" if (loc or "").strip().lower().startswith(("@", "at")) else "neutral",
                location=(loc or "").strip() or None,
                city_state=None,
                status=status,
                result=result,
                score_team=our_score,
                score_opponent=opp_score,
                conference_game=False,
                source_url=url,
                source_system="sidearm",
                game_id=None,
                last_seen_utc=last_seen,
            )

        # basic standings (if visible on same site)
        standings_rows = response.css("table.standings tr, .standings-row")
        league = response.css(".standings-title::text, h2:contains('Standings')::text").get()
        for sr in standings_rows:
            t = sr.css("td:nth-child(1) a::text, td:nth-child(1)::text").get()
            overall = sr.css("td:contains('-')::text").get()
            conf = sr.css("td:contains('-') + td::text").get()

            ow = self._to_int(overall.split("-", 1)[0]) if overall else None
            ol = self._to_int(overall.split("-", 1)[1]) if overall and "-" in overall else None
            cw = self._to_int(conf.split("-", 1)[0]) if conf else None
            cl = self._to_int(conf.split("-", 1)[1]) if conf and "-" in conf else None

            if t:
                yield StandingItem(
                    league_name=(league or "").strip() or None,
                    team=t.strip(),
                    overall_wins=ow,
                    overall_losses=ol,
                    conference_wins=cw,
                    conference_losses=cl,
                    rank=None,
                    source_url=url,
                    source_system="sidearm",
                    last_seen_utc=last_seen,
                )
