from __future__ import annotations

import hashlib
from datetime import date
from typing import Dict, List, Sequence

from . import social_proof
from .classify import format_when, is_community_meditation, short_blurb
from .meditation import (
    format_tuesday_meditation_opener,
    meditation_event_block,
    public_meditation_title,
)
from .models import Event
from .paths import voice


def _with_social_proof(
    cap: Dict,
    *,
    campaign: str,
    platform: str,
    day_key: str,
) -> Dict:
    """Rotate playful shop-pride line into caption / first-comment metadata."""
    return social_proof.enrich_caption_dict(
        cap, campaign=campaign, platform=platform, day_key=day_key
    )


def _hashtags(platform: str, extra: Sequence[str] | None = None) -> List[str]:
    v = voice()
    tags = list(v["hashtags"]["core"])
    tags.extend(v["hashtags"].get("events") or [])
    if platform == "instagram":
        tags.extend(v["hashtags"].get("instagram_extra") or [])
    if extra:
        tags.extend(extra)
    # dedupe preserve order
    seen = set()
    out = []
    for t in tags:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out[:12]


def _signoff(seed: str, platform: str = "") -> str:
    v = voice()
    platform = (platform or "").lower()
    if platform == "facebook":
        opts = v.get("facebook_signoff_options") or v.get("signoff_options")
    elif platform == "instagram":
        opts = v.get("instagram_signoff_options") or v.get("signoff_options")
    else:
        opts = v.get("signoff_options")
    opts = list(opts or ["Come as you are."])

    banned = list((v.get("forbidden_signoffs_by_platform") or {}).get(platform) or [])
    # Facebook must never use retail "on the floor" closings.
    if platform == "facebook":
        banned.extend(["See you on the floor.", "on the floor"])
    banned_l = {b.lower() for b in banned if b}
    opts = [o for o in opts if not any(b in o.lower() for b in banned_l)]
    if not opts:
        opts = ["Come as you are."]

    idx = int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(opts)
    return opts[idx]


def _assert_not_generic(text: str) -> None:
    low = text.lower()
    for phrase in voice().get("forbidden_phrases") or []:
        if phrase.lower() in low:
            raise ValueError(f"Generic phrase blocked: {phrase}")


def _event_block(ev: Event, with_link: bool, *, under_day: bool = False) -> str:
    """One scannable event: title, when, optional URL — each on its own line.

    When under_day=True (week / week-ahead day sections), omit the weekday/date
    from the when line — the day header already carries it.
    Free community events get an explicit welcome note under the block.
    """
    if is_community_meditation(ev):
        return meditation_event_block(event=ev)
    when = format_when(ev)
    if under_day and " · " in when:
        when_line = when.split(" · ", 1)[1]
    elif under_day:
        when_line = ""  # all-day; day header is enough
    else:
        when_line = when
    lines = [f"• {ev.title}"]
    if when_line:
        lines.append(f"  {when_line}")
    if with_link and ev.url:
        lines.append(f"  {ev.url}")
    note = _free_community_note(ev)
    if note:
        lines.append(f"  {note}")
    return "\n".join(lines)


def _join_event_blocks(events: Sequence[Event], with_link: bool = True) -> str:
    """Blank line between events so expanded FB/IG posts are easy to scan."""
    return "\n\n".join(_event_block(e, with_link) for e in events)


def _join_event_blocks_by_day(events: Sequence[Event], with_link: bool = True) -> str:
    """Group multi-day lists under clear day headers; blank line between events."""
    from collections import OrderedDict

    from .ingest import parse_tec_datetime

    groups: "OrderedDict[tuple[str, str], list[Event]]" = OrderedDict()
    for ev in events:
        start = parse_tec_datetime(ev.start_date)
        if start:
            key = start.date().isoformat()
            label = start.strftime("%A, %B %d").replace(" 0", " ")
        else:
            key = (ev.start_date or "")[:10] or "unknown"
            label = key
        groups.setdefault((key, label), []).append(ev)

    sections: List[str] = []
    for (_key, label), day_events in groups.items():
        blocks = "\n\n".join(
            _event_block(e, with_link, under_day=True) for e in day_events
        )
        sections.append(f"{label}\n\n{blocks}")
    return "\n\n".join(sections)


def _tomorrow_hook(seed: str, *, day_label: str = "", title: str = "", kind: str = "multi") -> str:
    """Warm next-day opener (tomorrow-only morning posts)."""
    v = voice()
    if kind == "meditation":
        opts = list(v.get("tomorrow_meditation_openers") or [])
        fallback = "Tomorrow at Sacred Ground — Free Community Meditation."
        return _pick_rotating(opts, seed, fallback)
    if kind == "single":
        opts = list(v.get("tomorrow_single_openers") or [])
        fallback = "Tomorrow at Sacred Ground — {title}."
        raw = _pick_rotating(opts, seed, fallback)
        return raw.replace("{title}", title or "Sacred Ground")
    opts = list(v.get("tomorrow_openers") or [])
    fallback = "See what you can do tomorrow at Sacred Ground — {day_label}."
    raw = _pick_rotating(opts, seed, fallback)
    return raw.replace("{day_label}", day_label or "tomorrow")


def _today_hook(seed: str, *, day_label: str = "", title: str = "", kind: str = "multi") -> str:
    """Warm same-day opener for the 9am morning post (full today slate)."""
    v = voice()
    if kind == "single":
        opts = list(v.get("today_single_openers") or [])
        fallback = "Here’s today at Sacred Ground — {title}."
        raw = _pick_rotating(opts, seed, fallback)
        return raw.replace("{title}", title or "Sacred Ground")
    opts = list(v.get("today_openers") or [])
    fallback = "Here’s today at Sacred Ground — {day_label}."
    raw = _pick_rotating(opts, seed, fallback)
    return raw.replace("{day_label}", day_label or "today")


def _today_and_tomorrow_hook(seed: str, *, tomorrow_label: str = "") -> str:
    """Mixed horizon — full today + tomorrow; never lead with “tonight” at 9am."""
    v = voice()
    opts = list(v.get("today_and_tomorrow_openers") or [])
    fallback = "Here’s today at Sacred Ground, then what’s coming tomorrow."
    raw = _pick_rotating(opts, seed, fallback)
    return raw.replace("{tomorrow_label}", tomorrow_label or "tomorrow")


def _tonight_hook(seed: str, *, day_label: str = "", title: str = "", kind: str = "multi") -> str:
    """Afternoon/evening same-day openers (not the 9am morning path)."""
    v = voice()
    if kind == "single":
        opts = list(v.get("tonight_single_openers") or [])
        fallback = "Tonight at Sacred Ground — {title}."
        raw = _pick_rotating(opts, seed, fallback)
        return raw.replace("{title}", title or "Sacred Ground")
    opts = list(v.get("tonight_openers") or [])
    fallback = "See what’s happening tonight at Sacred Ground — {day_label}."
    raw = _pick_rotating(opts, seed, fallback)
    return raw.replace("{day_label}", day_label or "tonight")


def _date_stamp_afternoon_hook(
    hook: str, platform: str, day: date, plate_opener: str = ""
) -> str:
    """Threads (500) / TikTok title (~90) need a unique hook vs yesterday."""
    if platform not in ("threads", "tiktok"):
        return hook
    day_mark = f"{day.strftime('%A')} {day.month}/{day.day}"
    dated = f"{hook} ({day_mark})"
    if platform != "tiktok" or len(dated) <= 90:
        return dated
    short = (plate_opener or hook).split("—")[0].strip() or hook
    return f"{short} ({day_mark})"


def _tec_admin_blurb(text: str) -> bool:
    """True for TEC booking-admin crumbs that must not ship in a 5pm caption."""
    low = (text or "").lower()
    return any(
        n in low
        for n in (
            "choosing the",
            "attendance limit",
            "group session ·",
        )
    )


def _free_community_note(ev: Event) -> str:
    from .classify import is_free_community_event

    if is_free_community_event(ev):
        return "Free community gathering — all are welcome."
    # Soft fallback: cost Free + community cue in title (covers odd TEC variants).
    if "free" in (ev.cost or "").lower() and "community" in (ev.title or "").lower():
        return "Free community gathering — all are welcome."
    return ""


def _week_ahead_booking_cta(events: Sequence[Event]) -> str:
    """Booking closer — soften when the list includes a free community gathering."""
    from .classify import is_free_community_event

    has_free = any(is_free_community_event(e) for e in events)
    if has_free:
        return (
            "Book a session when you’re ready — free community gatherings "
            "are open to all."
        )
    return "Call to book a session or grab your spot online."


def caption_today(
    events: List[Event],
    platform: str,
    day: date,
    *,
    today_events: List[Event] | None = None,
    tonight_events: List[Event] | None = None,
    flyer_day: date | None = None,
    publish_day: date | None = None,
) -> Dict:
    """Morning caption — today full day first, then tomorrow.

    `day` is the tomorrow/target calendar day. `today_events` is the publish-day
    full slate (not evening-only). Legacy ``tonight_events`` is accepted as an
    alias for ``today_events`` but wording is always today-first — never “tonight”
    for the 9am morning post when daytime sessions exist.
    """
    today = list(today_events if today_events is not None else (tonight_events or []))
    tomorrow = list(events or [])
    # If caller passed a combined list, split by calendar day when today not set.
    if not today and tomorrow:
        from .ingest import parse_tec_datetime

        split_today, split_m = [], []
        for ev in tomorrow:
            start = parse_tec_datetime(ev.start_date)
            if start and start.date() != day:
                split_today.append(ev)
            else:
                split_m.append(ev)
        if split_today:
            today, tomorrow = split_today, split_m

    from . import celestial as cel_mod

    pub = publish_day or flyer_day
    cel_morning = cel_mod.celestial_morning_for(pub) if pub else None
    cel_today_opener = ""
    if cel_morning:
        cel_today_opener = str(cel_morning[1].get("caption_today") or "").strip()

    if not tomorrow and not today:
        if cel_today_opener:
            # Celestial morning with empty shop calendar — still post.
            seed = f"today|celestial|{pub.isoformat()}|{platform}"
            hook = cel_today_opener
            body = (
                hook
                + "\n\n"
                + "Come as you are — Sacred Ground is open for the sky and for you.\n"
                + "https://shopsacredground.com/events/\n"
                + "847-749-3922"
            )
            body = _with_house_invite(
                body, pub or day, "today", after_hook=hook
            )
            tags = _hashtags(platform)
            text = body + "\n\n" + " ".join(tags) + "\n\n" + _signoff(seed, platform)
            _assert_not_generic(text)
            return _with_social_proof(
                {"text": text, "hashtags": tags, "hook": hook},
                campaign="today",
                platform=platform,
                day_key=(pub or day).isoformat(),
            )
        return caption_today_visit(platform, day)

    day_label = day.strftime("%A, %B %d").replace(" 0", " ")
    today_label = (publish_day or flyer_day or day).strftime("%A, %B %d").replace(
        " 0", " "
    )
    if today and publish_day is None and flyer_day is None:
        from .ingest import parse_tec_datetime

        start0 = parse_tec_datetime(today[0].start_date)
        if start0:
            today_label = start0.strftime("%A, %B %d").replace(" 0", " ")

    with_links = True
    seed = f"today|{day.isoformat()}|{platform}"

    def _today_section() -> str:
        return "Today at Sacred Ground\n\n" + _join_event_blocks(today, with_links)

    def _tomorrow_multi_section() -> str:
        return (
            _join_event_blocks(tomorrow, with_links)
            + "\n\nDetails & signup on each event page."
        )

    # --- today only ---
    if today and not tomorrow:
        if cel_today_opener:
            hook = cel_today_opener
            body = hook + "\n\n" + _join_event_blocks(today, with_links)
        elif len(today) == 1:
            hook = _today_hook(
                f"{seed}|today-single", title=today[0].title, kind="single"
            )
            body = hook + "\n\n" + _join_event_blocks(today, with_links)
        else:
            hook = _today_hook(
                f"{seed}|today-multi", day_label=today_label, kind="multi"
            )
            body = hook + "\n\n" + _join_event_blocks(today, with_links)

    # --- mixed: today + tomorrow (always today-first) ---
    elif today and tomorrow:
        hook = cel_today_opener or _today_and_tomorrow_hook(
            f"{seed}|mixed-today", tomorrow_label=day_label
        )
        body = (
            hook
            + "\n\n"
            + _today_section()
            + "\n\nTomorrow at Sacred Ground\n\n"
            + _tomorrow_multi_section()
        )

    # --- tomorrow only (today empty) — celestial morning still leads with today ---
    elif cel_today_opener and tomorrow:
        hook = cel_today_opener
        body = (
            hook
            + "\n\nTomorrow at Sacred Ground\n\n"
            + _tomorrow_multi_section()
        )

    # --- tomorrow only (today empty) ---
    elif len(tomorrow) == 1:
        ev = tomorrow[0]
        if is_community_meditation(ev):
            hook = _tomorrow_hook(f"{seed}|med", kind="meditation")
            body = hook + "\n\n" + meditation_event_block(day=day, event=ev)
        else:
            blurb = short_blurb(ev, 180)
            hook = _tomorrow_hook(f"{seed}|single", title=ev.title, kind="single")
            body_bits = [hook, format_when(ev)]
            note = _free_community_note(ev)
            if note:
                body_bits.append(note)
            if blurb:
                body_bits.append(blurb)
            body_bits.append(ev.url)
            body = "\n\n".join(body_bits)
    else:
        hook = _tomorrow_hook(f"{seed}|multi", day_label=day_label, kind="multi")
        body = hook + "\n\n" + _tomorrow_multi_section()

    invite_day = publish_day or flyer_day or day
    from . import morning_flyers as mf

    flyer = mf.flyer_entry_for_day(invite_day) or {}
    sale = str(flyer.get("caption_sale") or "").strip()
    if sale and sale not in body:
        rest = body[len(hook) :].lstrip("\n") if body.startswith(hook) else body
        body = hook + "\n\n" + sale + ("\n\n" + rest if rest else "")
    body = _with_house_invite(body, invite_day, "today", after_hook=hook)
    body += "\n\n" + _signoff(seed, platform)
    tags = _hashtags(platform)
    text = body + "\n\n" + " ".join(tags)
    _assert_not_generic(text)
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="today",
        platform=platform,
        day_key=invite_day.isoformat(),
    )


def caption_today_visit(platform: str, day: date) -> Dict:
    """Empty next-day calendar — still post a warm visit/brand invite."""
    day_label = day.strftime("%A, %B %d").replace(" 0", " ")
    hook = "Tomorrow’s a beautiful day to visit Sacred Ground."
    body = (
        f"{hook}\n\n"
        f"Nothing fixed on the calendar for {day_label} — come browse anyway.\n\n"
        "Crystals, books, gifts, and a floor full of curious finds in "
        "Arlington Heights.\n\n"
        "Come for cool and unusual things whenever you need a little sparkle.\n"
        "847-749-3922\n"
        "https://shopsacredground.com/"
    )
    body = _with_house_invite(body, day, "visit", after_hook=hook)
    body += "\n\n" + _signoff(f"today-visit|{day.isoformat()}|{platform}", platform)
    tags = _hashtags(platform)
    text = body + "\n\n" + " ".join(tags)
    _assert_not_generic(text)
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="visit",
        platform=platform,
        day_key=day.isoformat(),
    )


def caption_week(events: List[Event], platform: str, week_start: date) -> Dict:
    if not events:
        raise ValueError("week caption requires events")
    from datetime import timedelta

    week_end = week_start + timedelta(days=6)
    range_label = f"{week_start.strftime('%b %d').replace(' 0',' ')}–{week_end.strftime('%b %d').replace(' 0',' ')}"
    hook = f"This week at Sacred Ground ({range_label})."
    body = hook + "\n\n" + _join_event_blocks_by_day(events, True)
    body += "\n\nCome for one — or make a day of it."
    body += "\n\n" + _signoff(f"week|{week_start.isoformat()}|{platform}", platform)
    tags = _hashtags(platform)
    text = body + "\n\n" + " ".join(tags)
    if platform == "instagram":
        max_chars = int(voice().get("instagram_style", {}).get("max_chars") or 2100)
        if len(text) > max_chars:
            text = text[: max_chars - 1].rsplit(" ", 1)[0] + "…"
    _assert_not_generic(text)
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="week",
        platform=platform,
        day_key=week_start.isoformat(),
    )


def _pick_rotating(opts: List[str], seed: str, fallback: str) -> str:
    cleaned = [o.rstrip() for o in opts if o and str(o).strip()]
    if not cleaned:
        return fallback
    idx = int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(cleaned)
    return cleaned[idx]


def _week_ahead_opener(seed: str) -> str:
    cfg = voice()
    opts = list(cfg.get("week_ahead_openers") or [])
    if not opts and cfg.get("week_ahead_opener"):
        opts = [str(cfg["week_ahead_opener"])]
    # Never append stale “this week” closings.
    opts = [o for o in opts if o and "this week" not in o.lower()]
    return _pick_rotating(
        opts,
        seed,
        "As evening settles over the shop, we’re reminded tomorrow is another day—and there’s much more to come.",
    )


def _with_house_invite(
    body: str,
    day: date | None,
    campaign: str,
    *,
    after_hook: str = "",
) -> str:
    """Put the house invite at the top of the list — right after the opener."""
    extra = social_proof.house_invite_for(
        day, campaign=campaign, field="night_block"
    )
    if not extra or extra.lower() in (body or "").lower():
        return body
    hook = (after_hook or "").rstrip()
    if hook and (body or "").startswith(hook):
        tail = (body[len(hook) :]).lstrip("\n")
        return hook + "\n\n" + extra + ("\n\n" + tail if tail else "")
    return extra + "\n\n" + (body or "").lstrip()


def _week_ahead_night_block(seed: str, day: date | None = None) -> str:
    cfg = voice()
    opts = list(cfg.get("week_ahead_night_blocks") or [])
    if not opts and cfg.get("week_ahead_night_block"):
        opts = [str(cfg["week_ahead_night_block"])]
    return _pick_rotating(
        opts,
        seed,
        "If you’re not done for the night yet…\n"
        "Peek at the Observatory — it changes every day.\n"
        "https://shopsacredground.com/sacred-ground-observatory/\n\n"
        "And don’t forget the Library: download a meditation or playlist, "
        "find something to watch or listen to, or explore sacred chanting and music.\n"
        "https://shopsacredground.com/library/",
    )


def _week_ahead_closer(seed: str, day: date | None = None) -> str:
    """Pick a goodnight closer. Day-ordinal rotation so nights never stick on one line."""
    cfg = voice()
    opts = [o.rstrip() for o in (cfg.get("week_ahead_closers") or []) if o and str(o).strip()]
    fallback = "The door is always open...we will leave the light on"
    if not opts:
        return fallback
    if day is not None:
        return opts[day.toordinal() % len(opts)]
    return _pick_rotating(opts, seed, fallback)


def caption_week_ahead(events: List[Event], platform: str, day: date) -> Dict:
    """Daily evening planner — next 2 days starting tomorrow; night creative photo.

    `day` is the publish calendar day (e.g. Saturday). Event blocks should already
    be tomorrow + day-after only — never the publish day's full slate.

    Celestial night-before: lead with “tomorrow’s [event]…” when configured;
    shop listings still follow when present.
    """
    from . import celestial as cel_mod
    from .atmosphere import atmosphere_config, date_plate_is_retired

    cel = cel_mod.celestial_night_for(day)
    cel_opener = ""
    if cel:
        cel_opener = str(cel[1].get("caption_tomorrow") or "").strip()
    date_plate = ((atmosphere_config().get("nighttime") or {}).get("date_plates") or {}).get(
        day.isoformat()
    )
    plate_opener = ""
    if isinstance(date_plate, dict) and not date_plate_is_retired(date_plate):
        plate_opener = str(date_plate.get("caption_opener") or "").strip()

    if not events and not (plate_opener or cel_opener):
        raise ValueError("week_ahead caption requires events")

    cfg = voice()
    seed = f"week_ahead|{day.isoformat()}|{platform}"
    # Separate seeds so opener / night block / closer don't lock to the same index.
    hook = plate_opener or cel_opener or _week_ahead_opener(f"{seed}|opener")
    if events:
        rest = _join_event_blocks_by_day(events, True)
    else:
        rest = "Come as you are — Sacred Ground is here for the sky and for you."
    body = _with_house_invite(
        hook + "\n\n" + rest, day, "week_ahead", after_hook=hook
    )
    night = _week_ahead_night_block(f"{seed}|night", day=day)
    if night:
        body += "\n\n" + night
    if events:
        body += "\n\n" + _week_ahead_booking_cta(events)
    else:
        body += "\n\nSee what’s happening → https://shopsacredground.com/events/"
    body += "\n847-749-3922"
    body += "\nhttps://shopsacredground.com/events/"
    # Standalone goodnight — day-based so FB+IG match and consecutive nights differ.
    closer = _week_ahead_closer(f"{seed}|closer", day=day)
    body += "\n\n" + closer
    tags = _hashtags(platform)
    text = body + "\n\n" + " ".join(tags)
    if platform == "instagram":
        max_chars = int(cfg.get("instagram_style", {}).get("max_chars") or 2100)
        if len(text) > max_chars:
            text = text[: max_chars - 1].rsplit(" ", 1)[0] + "…"
    _assert_not_generic(text)
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="week_ahead",
        platform=platform,
        day_key=day.isoformat(),
    )


def caption_tuesday_meditation(platform: str, day: date) -> Dict:
    """Standalone Tuesday Free Community Meditation post (not the morning tomorrow lineup)."""
    seed = f"tuesday_meditation|{day.isoformat()}|{platform}"
    openers = list(voice().get("tuesday_meditation_openers") or [])
    raw_hook = _pick_rotating(
        openers,
        f"{seed}|opener",
        "Tonight at Sacred Ground — Free Community Meditation.",
    )
    # Never name who leads — host roster is ops-only (Founder 2026-08-09).
    hook = format_tuesday_meditation_opener(raw_hook)
    body = hook + "\n\n" + meditation_event_block(day=day)
    body = _with_house_invite(body, day, "tuesday_meditation", after_hook=hook)
    body += "\n\n" + _signoff(seed, platform)
    tags = _hashtags(platform)
    text = body + "\n\n" + " ".join(tags)
    _assert_not_generic(text)
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="tuesday_meditation",
        platform=platform,
        day_key=day.isoformat(),
    )


def caption_afternoon_spotlight(
    event: Event | None,
    platform: str,
    day: date,
    *,
    day_events: List[Event] | None = None,
) -> Dict:
    """Afternoon 5pm: pinned campaign plate; sale-body stays single-event."""
    seed = f"afternoon_spotlight|{day.isoformat()}|{platform}"
    from .images import _afternoon_plate_for_day

    pinned = _afternoon_plate_for_day(day) or {}
    plate_opener = str(pinned.get("caption_opener") or "").strip()
    plate_body = str(pinned.get("caption_body") or "").strip()
    list_day = bool(pinned.get("list_day_events"))
    if plate_body:
        hook = plate_opener or "This afternoon from Sacred Ground."
        exclude: set = set()
        raw_id = pinned.get("spotlight_event_id")
        if raw_id is not None and str(raw_id).strip() != "":
            try:
                exclude.add(int(raw_id))
            except (TypeError, ValueError):
                exclude.add(raw_id)
        parts = [hook]
        # Sale / Founder body plates stay single-event unless the plate
        # explicitly lists the rest of the day (Witches Night).
        if not list_day and event is not None:
            if is_community_meditation(event):
                parts.append(meditation_event_block(day=day, event=event))
                if event.url:
                    parts.append(event.url)
            else:
                when = format_when(event)
                note = _free_community_note(event)
                blurb = short_blurb(event, 200)
                parts.append(when)
                if note:
                    parts.append(note)
                if blurb:
                    parts.append(blurb)
                if event.url:
                    parts.append(event.url)
        parts.append(plate_body)
        if list_day:
            others = [
                ev
                for ev in (day_events or [])
                if getattr(ev, "id", None) not in exclude
            ]
            if (
                not others
                and event is not None
                and getattr(event, "id", None) not in exclude
            ):
                others = [event]
            if others:
                parts.append(
                    "Also today at Sacred Ground\n\n" + _join_event_blocks(others)
                )
        hook = _date_stamp_afternoon_hook(hook, platform, day, plate_opener)
        if parts:
            parts[0] = hook
        parts.append("847-749-3922")
        body = _with_house_invite(
            "\n\n".join(parts), day, "afternoon_spotlight", after_hook=hook
        )
        body += "\n\n" + _signoff(seed, platform)
        tags = _hashtags(platform)
        text = body + "\n\n" + " ".join(tags)
        _assert_not_generic(text)
        return _with_social_proof(
            {"text": text, "hashtags": tags, "hook": hook},
            campaign="afternoon_spotlight",
            platform=platform,
            day_key=day.isoformat(),
        )
    if event is None:
        hook = plate_opener or "A little afternoon light from Sacred Ground."
        hook = _date_stamp_afternoon_hook(hook, platform, day, plate_opener)
        body = (
            f"{hook}\n\n"
            "Crystals, curious finds, and a soft place to land in Arlington Heights.\n"
            "Come browse when the day needs a spark.\n"
            "847-749-3922\n"
            "https://shopsacredground.com/"
        )
        body = _with_house_invite(
            body, day, "afternoon_spotlight", after_hook=hook
        )
        body += "\n\n" + _signoff(seed, platform)
        tags = _hashtags(platform)
        text = body + "\n\n" + " ".join(tags)
        _assert_not_generic(text)
        return _with_social_proof(
            {"text": text, "hashtags": tags, "hook": hook},
            campaign="afternoon_spotlight",
            platform=platform,
            day_key=day.isoformat(),
        )

    when = format_when(event)
    blurb = short_blurb(event, 200)
    note = _free_community_note(event)
    from .ingest import parse_tec_datetime

    start = parse_tec_datetime(event.start_date)
    same_day = bool(start and start.date() == day)
    if same_day:
        openers = list(voice().get("afternoon_spotlight_tonight_openers") or [])
        fallback = "Tonight at Sacred Ground — {title}."
    else:
        openers = list(voice().get("afternoon_spotlight_tomorrow_openers") or [])
        fallback = "Looking ahead — {title} at Sacred Ground."
    raw = _pick_rotating(openers, f"{seed}|opener", fallback)
    # Standing Tuesday meditation: never name who leads (Founder Aug 9).
    if is_community_meditation(event):
        hook = plate_opener or raw.replace("{title}", public_meditation_title(event))
        parts = [hook, meditation_event_block(day=day, event=event)]
        if event.url:
            parts.append(event.url)
        parts.append("847-749-3922")
    else:
        hook = plate_opener or raw.replace("{title}", event.title)
        parts = [hook]
        if plate_opener:
            parts.append(event.title)
        parts.append(when)
        if note:
            parts.append(note)
        if blurb and not _tec_admin_blurb(blurb):
            parts.append(blurb)
        parts.append(event.url)
        parts.append("847-749-3922")
    hook = _date_stamp_afternoon_hook(hook, platform, day, plate_opener)
    if parts:
        parts[0] = hook
    body = _with_house_invite(
        "\n\n".join(parts), day, "afternoon_spotlight", after_hook=hook
    )
    body += "\n\n" + _signoff(seed, platform)
    tags = _hashtags(platform)
    text = body + "\n\n" + " ".join(tags)
    _assert_not_generic(text)
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="afternoon_spotlight",
        platform=platform,
        day_key=day.isoformat(),
    )


def caption_spotlight(event: Event, platform: str, reminder_day: int | None = None) -> Dict:
    when = format_when(event)
    blurb = short_blurb(event, 220)
    if reminder_day == 1:
        hook = f"Tomorrow at Sacred Ground: {event.title}."
    elif reminder_day == 3:
        hook = f"Three days out — {event.title}."
    elif reminder_day == 7:
        hook = f"One week until {event.title}."
    else:
        hook = f"Spotlight: {event.title}."

    parts = [hook, when]
    if blurb:
        parts.append(blurb)
    if event.categories:
        parts.append("Filed under: " + ", ".join(event.categories[:3]))
    parts.append(event.url)
    parts.append(_signoff(f"spotlight|{event.id}|{platform}|{reminder_day}", platform))
    body = "\n\n".join(parts)
    tags = _hashtags(platform, ["#SpecialEvent"] if event.is_special else None)
    text = body + "\n\n" + " ".join(tags)
    _assert_not_generic(text)
    day_key = (event.start_date or "")[:10] or "spotlight"
    return _with_social_proof(
        {"text": text, "hashtags": tags, "hook": hook},
        campaign="spotlight",
        platform=platform,
        day_key=day_key,
    )
