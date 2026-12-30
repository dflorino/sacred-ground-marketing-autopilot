from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from . import captions, classify, images, schedule, store
from .control import is_paused, phase, publish_allowed
from .ingest import fetch_tec_event, load_events, parse_tec_datetime, today_local, tzinfo
from .models import DraftPackage, Event
from .paths import settings
from .publication_holds import slot_hold


def _now_iso() -> str:
    return datetime.now(tzinfo()).isoformat()


def _event_dicts(events: List[Event]) -> List[Dict[str, Any]]:
    return [e.to_dict() for e in events]


def _links(events: List[Event]) -> List[str]:
    return [e.url for e in events if e.url]


def _campaign_auto_publish(campaign: str) -> bool:
    camp = (settings().get("campaigns") or {}).get(campaign) or {}
    return bool(camp.get("auto_publish"))


def _image_never_reuse_blocked(image) -> bool:
    """True when plan_image refused every already-used media URL."""
    if image is None:
        return True
    rule = str(getattr(image, "rule", "") or "")
    url = getattr(image, "url", None)
    return rule == "reuse_blocked" or not url


def _norm_event_url(url: str) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw if "://" in raw else f"https://shopsacredground.com{raw}")
    path = (parsed.path or "/").rstrip("/") or "/"
    return path.lower()


def _event_on_day(ev: Event, day: date, *, event_id: int) -> Event:
    """Keep wall-clock hours; land the occurrence on the plate's Chicago day."""
    start = parse_tec_datetime(ev.start_date)
    end = parse_tec_datetime(ev.end_date)
    start_s = ev.start_date
    end_s = ev.end_date
    if start:
        start_s = start.replace(
            year=day.year, month=day.month, day=day.day
        ).strftime("%Y-%m-%d %H:%M:%S")
    if end:
        end_s = end.replace(
            year=day.year, month=day.month, day=day.day
        ).strftime("%Y-%m-%d %H:%M:%S")
    return replace(ev, id=event_id, start_date=start_s, end_date=end_s)


def _apply_plate_spotlight_event(
    events: List[Event],
    pinned: Optional[Dict[str, Any]],
    picked: Optional[Event],
    *,
    day: Optional[date] = None,
) -> Optional[Event]:
    """Honor afternoon_spotlight_plates.json spotlight_event_id when present.

    Leftover daytime sessions can drop off TEC's upcoming feed before 4pm.
    Fetch by id, then clone a same-series future occurrence onto the plate day.
    """
    if not pinned:
        return picked
    raw_id = pinned.get("spotlight_event_id")
    if raw_id is None or str(raw_id).strip() == "":
        # Theme / visit plate with no pinned host: keep a same-day leftover
        # if pick already found one, but never caption tomorrow's standout
        # on today's still (Dec 6 oil / empty Sunday).
        if picked is None or day is None:
            return picked
        start = parse_tec_datetime(picked.start_date)
        if start and start.date() != day:
            return None
        return picked
    try:
        want = int(raw_id)
    except (TypeError, ValueError):
        return picked
    for ev in events:
        if int(getattr(ev, "id", 0) or 0) == want:
            return ev
    fetched = None
    try:
        fetched = fetch_tec_event(want)
    except Exception:
        fetched = None
    if fetched is not None:
        return fetched
    on = day or today_local()
    want_url = _norm_event_url(str(pinned.get("event_url") or ""))
    if want_url:
        for ev in events:
            if _norm_event_url(ev.url) == want_url:
                return _event_on_day(ev, on, event_id=want)
    label = str(pinned.get("label") or "").lower()
    needles = [n for n in ("tai chi", "sherry", "reiki share") if n in label]
    if needles:
        for ev in events:
            title = (ev.title or "").lower()
            if all(n in title for n in needles):
                return _event_on_day(ev, on, event_id=want)
    return picked


def _image_block_reason(image) -> str:
    rule = str(getattr(image, "rule", "") or "")
    if rule in ("morning_flyer_blocked", "required_plate_missing"):
        return rule
    if str(getattr(image, "source", "") or "") == "held" and rule:
        return rule
    return "image_never_reuse_blocked"


def _hold_skip(hold: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "campaign": hold["campaign"],
        "reason": hold["reason"],
        "hold": hold["id"],
        "date": hold["day"],
        "detail": hold["detail"],
    }


def _make_draft(
    *,
    campaign: str,
    platform: str,
    date_key: str,
    events: List[Event],
    caption: Dict[str, Any],
    image,
    sched,
    extra_fp: str = "",
    notes: Optional[List[str]] = None,
) -> Optional[Dict[str, Any]]:
    fp = store.fingerprint(
        campaign,
        date_key,
        platform,
        [e.id for e in events],
        extra=extra_fp,
    )
    blocked = store.is_blocked(fp)
    if blocked:
        return None

    created = _now_iso()
    did = store.draft_id(fp, created)
    allowed, reason = publish_allowed()
    # Today auto-publish still needs Phase 2+ and not paused; campaign flag
    # unlocks approval, but phase_1 / pause still block.
    if allowed and _campaign_auto_publish(campaign):
        reason = None
    elif not allowed:
        pass
    pkg = DraftPackage(
        id=did,
        version="1.0",
        campaign=campaign,
        platform=platform,
        status="draft",
        approval_status="pending",
        fingerprint=fp,
        created_at=created,
        timezone=settings()["timezone"],
        schedule_recommendation=sched.to_dict(),
        caption=caption,
        image=image.to_dict(),
        events=_event_dicts(events),
        links=_links(events),
        phase=phase(),
        publish_blocked_reason=None if allowed else reason,
        notes=notes or [],
    )
    path = store.save_draft(pkg.to_dict())
    out = pkg.to_dict()
    out["_path"] = path
    return out


def _auto_ready_for_publish(draft_id: str) -> Dict[str, Any]:
    """Mark today drafts approved when campaign auto_publish is on (Phase 2+)."""
    allowed, reason = publish_allowed()
    if not allowed:
        return store.update_draft(
            draft_id,
            publish_blocked_reason=reason,
            notes=list(store.get_draft(draft_id).get("notes") or [])
            + [f"auto_publish pending: {reason}"],
        )
    return store.update_draft(
        draft_id,
        status="approved",
        approval_status="approved",
        reviewed_at=_now_iso(),
        publish_blocked_reason=None,
        notes=list(store.get_draft(draft_id).get("notes") or [])
        + ["auto_publish: approved for schedule/send"],
    )


def generate_batch(source: str = "auto", as_of: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Create draft packages for today / week / spotlights.

    For Automations / production: use source="live-strict".
    If WordPress/TEC refresh fails, return ok=False and create zero drafts
    (never silently use stale cache).

    Respects pause for *publishing* only — drafts still generate when paused
    so the queue stays warm; set notes accordingly.
    """
    day = today_local(as_of)
    try:
        events_raw, source_used = load_events(source)
    except Exception as exc:
        return {
            "ok": False,
            "error": "wordpress_refresh_failed",
            "message": str(exc),
            "as_of": day.isoformat(),
            "source_requested": source,
            "drafts_created": 0,
            "drafts": [],
            "draft_skips": [],
            "phase": phase(),
            "paused": is_paused(),
        }

    # Guard: live-strict must never report a non-live source
    if source in ("live", "live-strict") and source_used != "live":
        return {
            "ok": False,
            "error": "wordpress_refresh_failed",
            "message": f"Expected live WordPress events, got source={source_used}",
            "as_of": day.isoformat(),
            "source_requested": source,
            "drafts_created": 0,
            "drafts": [],
            "draft_skips": [],
            "phase": phase(),
            "paused": is_paused(),
        }

    events, skipped = classify.filter_valid(events_raw, on=day)

    created: List[Dict[str, Any]] = []
    skipped_drafts: List[Dict[str, Any]] = []
    default_platforms = list(settings().get("platforms") or ["facebook", "instagram"])
    cfg = settings()

    def campaign_platforms(key: str) -> List[str]:
        camp = (cfg.get("campaigns") or {}).get(key) or {}
        plats = list(camp.get("platforms") or [])
        return plats if plats else list(default_platforms)

    notes_base: List[str] = []
    if is_paused():
        notes_base.append("Autopilot paused — drafts only; no schedule/publish.")

    # Morning campaign: full publish-day slate + tomorrow.
    # date_key / schedule stay on publish day so publish-today finds drafts.
    today_cfg = (cfg.get("campaigns") or {}).get("today") or {}
    as_of_dt = as_of
    if as_of_dt is None:
        as_of_dt = datetime.now(tzinfo())
    elif as_of_dt.tzinfo is None:
        as_of_dt = as_of_dt.replace(tzinfo=tzinfo())

    combined_morning, tomorrow_events, publish_day_events, event_day = (
        classify.morning_lineup_events(events, day, after=as_of_dt)
        if today_cfg.get("enabled", True)
        else ([], [], [], schedule.morning_target_day(day))
    )
    # Flyer day: prefer today’s flyer when publish-day has events; else tomorrow.
    # Celestial morning-of always uses publish day so the celestial plate wins.
    from . import celestial as cel_mod

    cel_morning_hit = cel_mod.celestial_morning_for(day)
    flyer_day = day if (publish_day_events or cel_morning_hit) else event_day

    flyer_ensure: Dict[str, Any] = {}
    try:
        from . import morning_flyers as mf

        # Ensure publish-day + tomorrow so either flyer plate is ready.
        flyer_ensure = mf.ensure_flyers_for_range(
            days=2, start=day, events=events, force=False
        )
        if flyer_ensure.get("needs_upload"):
            notes_base.append(
                "morning_flyer_needs_upload:"
                + ",".join(flyer_ensure.get("needs_upload") or [])
            )
    except Exception as exc:
        notes_base.append(f"morning_flyer_ensure_failed:{exc}")

    # --- Morning / "today" campaign ---
    from . import cinematic_publish

    morning_hold = (
        slot_hold("today", day)
        or slot_hold("today", flyer_day)
        or cinematic_publish.planning_hold(day, flyer_day, events_raw)
    )
    if today_cfg.get("enabled", True) and morning_hold:
        skipped_drafts.append(_hold_skip(morning_hold))
    elif today_cfg.get("enabled", True):
        store.retire_stale_morning_drafts(day_key=day.isoformat())
        morning_events = classify.cap_events(
            combined_morning,
            int(cfg.get("max_today_events_in_caption") or 8),
        )
        # Keep today/tomorrow slices aligned with the capped combined list.
        morning_ids = {e.id for e in morning_events}
        today_slice = [e for e in publish_day_events if e.id in morning_ids]
        tomorrow_slice = [e for e in tomorrow_events if e.id in morning_ids]
        empty_ok = bool(today_cfg.get("empty_day_fallback", True))
        if morning_events or empty_ok or cel_morning_hit:
            sched = schedule.schedule_today(day)
            # Single-image mode (Founder Aug 10 2026): one plate for FB+IG.
            shared_img = images.plan_image(
                morning_events,
                "today",
                day=flyer_day,
                platform="facebook",
            )
            from . import morning_flyers as mf
            from .models import ImagePlan

            locked_url = mf.founder_approved_flyer_url(flyer_day, "facebook")
            if locked_url:
                shared_img = ImagePlan(
                    source="morning_flyer",
                    url=locked_url,
                    event_id=shared_img.event_id,
                    recommendation=(
                        f"Founder-locked morning flyer for {flyer_day.isoformat()} "
                        "(config/morning_flyers.json — overrides stale compositor uploads)."
                    ),
                    rule="morning_flyer",
                    prebranded=True,
                )
            elif shared_img.url and not mf.morning_image_url_is_authorized(
                flyer_day, str(shared_img.url), platform="facebook"
            ):
                skipped_drafts.append(
                    {
                        "campaign": "today",
                        "reason": "unauthorized_morning_flyer_image",
                        "detail": str(shared_img.url),
                    }
                )
                shared_img = ImagePlan(
                    source="reuse_blocked",
                    url=None,
                    recommendation="Morning flyer URL failed authorization gate.",
                    rule="reuse_blocked",
                )
            if _image_never_reuse_blocked(shared_img):
                skipped_drafts.append(
                    {
                        "campaign": "today",
                        "reason": _image_block_reason(shared_img),
                        "detail": getattr(shared_img, "recommendation", "") or "",
                    }
                )
            else:
                cinematic_entry = mf.flyer_entry_for_day(flyer_day) or {}
                is_cinematic = cinematic_publish.cinematic_block(cinematic_entry) is not None
                for platform in campaign_platforms("today"):
                    img = shared_img
                    if is_cinematic:
                        img = ImagePlan(
                            source="morning_flyer",
                            url=cinematic_publish.routed_url(cinematic_entry, platform),
                            event_id=shared_img.event_id,
                            recommendation=(
                                f"Approved cinematic morning for {flyer_day.isoformat()} "
                                f"({cinematic_publish.ROUTES.get(platform)} version)."
                            ),
                            rule="morning_flyer",
                            prebranded=True,
                        )
                    prebranded = bool(
                        getattr(img, "prebranded", False)
                    ) or images.skip_brand_overlays(img)
                    camp_word = schedule.morning_campaign_word(
                        flyer_day=flyer_day,
                        publish_day=day,
                        prebranded=prebranded,
                    )
                    visit_notes = notes_base + [
                        f"event_day:{event_day.isoformat()}",
                        f"flyer_day:{flyer_day.isoformat()}",
                        f"campaign_word:{camp_word or 'skip_prebranded'}",
                    ]
                    if cel_morning_hit:
                        visit_notes.append(f"celestial_morning:{cel_morning_hit[0]}")
                    if is_cinematic:
                        visit_notes.append(f"cinematic_calendar_verified:{flyer_day.isoformat()}")
                    if prebranded:
                        visit_notes.append("skip_brand_overlays:prebranded_flyer")
                    if today_slice:
                        visit_notes.append(
                            "includes_publish_day:"
                            + ",".join(str(e.id) for e in today_slice)
                        )
                    if not morning_events:
                        visit_notes.append("empty_day_visit")
                    rule_note = (
                        f"image_rule:{img.rule}" if getattr(img, "rule", None) else None
                    )
                    day_notes = visit_notes + ([rule_note] if rule_note else [])
                    cap = captions.caption_today(
                        tomorrow_slice,
                        platform,
                        event_day,
                        today_events=today_slice,
                        flyer_day=flyer_day,
                        publish_day=day,
                    )
                    draft = _make_draft(
                        campaign="today",
                        platform=platform,
                        date_key=day.isoformat(),
                        events=morning_events,
                        caption=cap,
                        image=img,
                        sched=sched,
                        extra_fp="empty_visit" if not morning_events else "",
                        notes=day_notes,
                    )
                    if draft:
                        if (
                            today_cfg.get("auto_publish")
                            and not is_paused()
                            and mf.today_auto_publish_allowed(flyer_day)
                        ):
                            draft = _auto_ready_for_publish(draft["id"])
                        created.append(draft)
                    else:
                        skipped_drafts.append(
                            {
                                "campaign": "today",
                                "platform": platform,
                                "reason": "duplicate_or_override",
                            }
                        )
                if is_cinematic:
                    for platform in campaign_platforms("today"):
                        images.record_image_use(
                            day=flyer_day,
                            url=cinematic_publish.routed_url(cinematic_entry, platform),
                            rule="morning_flyer",
                            campaign="today",
                            platform=platform,
                        )
                elif shared_img.url:
                    images.record_image_use(
                        day=flyer_day,
                        url=shared_img.url,
                        rule=str(shared_img.rule or shared_img.source),
                        campaign="today",
                    )
        else:
            skipped_drafts.append(
                {"campaign": "today", "reason": "no_events_for_target_day"}
            )

    # --- Week (always refresh Monday key; generate any day for current week) ---
    week_start = classify.week_start_for(day)
    week_events = classify.cap_events(
        classify.events_in_week(events, week_start),
        int(cfg.get("max_week_events_in_caption") or 10),
    )
    if week_events and cfg["campaigns"]["week"].get("enabled", True):
        img = images.plan_image(week_events, "week")
        sched = schedule.schedule_week(week_start)
        for platform in campaign_platforms("week"):
            cap = captions.caption_week(week_events, platform, week_start)
            draft = _make_draft(
                campaign="week",
                platform=platform,
                date_key=week_start.isoformat(),
                events=week_events,
                caption=cap,
                image=img,
                sched=sched,
                notes=notes_base,
            )
            if draft:
                created.append(draft)
            else:
                skipped_drafts.append(
                    {
                        "campaign": "week",
                        "platform": platform,
                        "reason": "duplicate_or_override",
                    }
                )
    elif not week_events:
        skipped_drafts.append({"campaign": "week", "reason": "no_events_this_week"})

    # --- Afternoon spotlight (daily 5pm: one engaging event) ---
    from . import slot_readiness

    af_cfg = (cfg.get("campaigns") or {}).get("afternoon_spotlight") or {}
    af_block = slot_readiness.afternoon_block(day) if af_cfg.get("enabled", True) else None
    if af_cfg.get("enabled", True) and af_block and af_block.get("reason") == "cinematic_short_owns_slot":
        skipped_drafts.append(
            {
                "campaign": "afternoon_spotlight",
                "reason": "cinematic_short_owns_slot",
                "detail": day.isoformat(),
            }
        )
    elif af_cfg.get("enabled", True) and af_block and af_block.get("reason") == "required_plate_missing":
        skipped_drafts.append(
            {
                "campaign": "afternoon_spotlight",
                "reason": "required_plate_missing",
                "detail": af_block.get("detail") or af_block.get("theme"),
                "theme": af_block.get("theme"),
            }
        )
    elif af_cfg.get("enabled", True):
        spotlight_ev = classify.pick_afternoon_spotlight(
            events, day, after=as_of_dt
        )
        day_events = classify.events_on_day(events, day)
        pinned_af = images._afternoon_plate_for_day(day)
        # Founder-locked date plates may pin the session on the still
        # (Nov 14 Robert cards leftover / Nov 15 Reiki Share 3–5) even when
        # start hour is before 17.
        spotlight_ev = _apply_plate_spotlight_event(
            events, pinned_af, spotlight_ev, day=day
        )
        list_day = bool(pinned_af and pinned_af.get("list_day_events"))
        if list_day and pinned_af:
            raw_pin = pinned_af.get("spotlight_event_id")
            if raw_pin is None or str(raw_pin).strip() == "":
                # Year-end rotating flyers list the day under the flyer body.
                # Do not pin a leftover host over that Founder copy.
                spotlight_ev = None
        empty_af = bool(af_cfg.get("empty_day_fallback", True))
        if spotlight_ev or empty_af or list_day:
            sched_af = schedule.schedule_afternoon_spotlight(day)
            af_events = [spotlight_ev] if spotlight_ev else []
            # Single-image mode: same media URL on Facebook and Instagram.
            # Hard exclude URLs already used today (morning etc.) even if ledger
            # write order is odd — different times of day never share a plate.
            af_exclude = list(images.urls_used_on_day(day, exclude_campaign="afternoon_spotlight"))
            shared_af = images.plan_image(
                af_events,
                "afternoon_spotlight",
                day=day,
                platform="facebook",
                exclude_urls=af_exclude,
            )
            if getattr(shared_af, "rule", None) == "required_plate_missing":
                skipped_drafts.append(
                    {
                        "campaign": "afternoon_spotlight",
                        "reason": "required_plate_missing",
                        "detail": getattr(shared_af, "recommendation", "") or "",
                    }
                )
            elif _image_never_reuse_blocked(shared_af):
                skipped_drafts.append(
                    {
                        "campaign": "afternoon_spotlight",
                        "reason": "image_never_reuse_blocked",
                        "detail": getattr(shared_af, "recommendation", "") or "",
                    }
                )
            else:
                for platform in campaign_platforms("afternoon_spotlight"):
                    img = shared_af
                    cap = captions.caption_afternoon_spotlight(
                        spotlight_ev,
                        platform,
                        day,
                        day_events=day_events,
                    )
                    af_notes = notes_base + ["afternoon_spotlight_5pm"]
                    if list_day and pinned_af:
                        af_notes.append(
                            "repeat_window:"
                            + str(pinned_af.get("id") or "afternoon_repeat")
                        )
                    if spotlight_ev:
                        af_notes.append(f"spotlight_event:{spotlight_ev.id}")
                    else:
                        af_notes.append("empty_afternoon_brand")
                    if img.rule:
                        af_notes.append(f"image_rule:{img.rule}")
                    extra_fp = ""
                    if list_day and pinned_af:
                        extra_fp = str(pinned_af.get("id") or "afternoon_repeat")
                    elif not spotlight_ev:
                        extra_fp = "brand_visit"
                    draft = _make_draft(
                        campaign="afternoon_spotlight",
                        platform=platform,
                        date_key=day.isoformat(),
                        events=day_events if list_day else af_events,
                        caption=cap,
                        image=img,
                        sched=sched_af,
                        extra_fp=extra_fp,
                        notes=af_notes,
                    )
                    if draft:
                        if af_cfg.get("auto_publish") and not is_paused():
                            draft = _auto_ready_for_publish(draft["id"])
                        created.append(draft)
                    else:
                        skipped_drafts.append(
                            {
                                "campaign": "afternoon_spotlight",
                                "platform": platform,
                                "reason": "duplicate_or_override",
                            }
                        )
                if shared_af.url:
                    images.record_image_use(
                        day=day,
                        url=shared_af.url,
                        rule=str(shared_af.rule or shared_af.source),
                        campaign="afternoon_spotlight",
                    )
        else:
            skipped_drafts.append(
                {"campaign": "afternoon_spotlight", "reason": "no_spotlight_event"}
            )

    # --- Week ahead (daily 7pm planner: next 2 days starting tomorrow) ---
    wa_cfg = (cfg.get("campaigns") or {}).get("week_ahead") or {}
    wa_hold = slot_hold("week_ahead", day)
    if wa_cfg.get("enabled", True) and wa_hold:
        skipped_drafts.append(_hold_skip(wa_hold))
    elif wa_cfg.get("enabled", True):
        # Sat 7pm → Sun+Mon only. Never include the publish day's calendar
        # (morning through night / same-day evening). Morning campaign owns tonight.
        ahead_events, window_start, horizon = classify.week_ahead_lineup_events(
            events,
            day,
            after=as_of_dt,
            max_events=int(cfg.get("max_week_ahead_events_in_caption") or 8),
        )
        # Retire stale unposted week-ahead drafts for tonight that still carry
        # an old 3-day window or founder Screenshot exterior rotation.
        skipped_drafts.extend(
            store.retire_stale_week_ahead_drafts(
                day=day,
                horizon_days=horizon,
            )
        )
        cel_night_hit = cel_mod.celestial_night_for(day)
        if ahead_events or cel_night_hit:
            sched = schedule.schedule_week_ahead(day)
            wa_created = 0
            # Single-image mode: same night plate on Facebook and Instagram.
            # Never reuse morning/afternoon URLs from earlier today.
            wa_exclude = list(images.urls_used_on_day(day, exclude_campaign="week_ahead"))
            shared_wa = images.plan_image(
                ahead_events,
                "week_ahead",
                day=day,
                platform="facebook",
                exclude_urls=wa_exclude,
            )
            if _image_never_reuse_blocked(shared_wa):
                skipped_drafts.append(
                    {
                        "campaign": "week_ahead",
                        "reason": "image_never_reuse_blocked",
                        "detail": getattr(shared_wa, "recommendation", "") or "",
                    }
                )
            else:
                for platform in campaign_platforms("week_ahead"):
                    img = shared_wa
                    cap = captions.caption_week_ahead(ahead_events, platform, day)
                    wa_notes = notes_base + [
                        "daily_7pm_upcoming",
                        f"horizon_days={horizon}",
                        f"horizon_start={window_start.isoformat()}",
                    ]
                    if cel_night_hit:
                        wa_notes.append(f"celestial_night:{cel_night_hit[0]}")
                    if img.rule:
                        wa_notes.append(f"image_rule:{img.rule}")
                    draft = _make_draft(
                        campaign="week_ahead",
                        platform=platform,
                        date_key=day.isoformat(),
                        events=ahead_events,
                        caption=cap,
                        image=img,
                        sched=sched,
                        notes=wa_notes,
                    )
                    if draft:
                        if wa_cfg.get("auto_publish") and not is_paused():
                            draft = _auto_ready_for_publish(draft["id"])
                        created.append(draft)
                        wa_created += 1
                    else:
                        skipped_drafts.append(
                            {
                                "campaign": "week_ahead",
                                "platform": platform,
                                "reason": "duplicate_or_override",
                            }
                        )
                if wa_created and shared_wa.url:
                    images.record_image_use(
                        day=day,
                        url=shared_wa.url,
                        rule=str(shared_wa.rule or shared_wa.source),
                        campaign="week_ahead",
                    )
        else:
            skipped_drafts.append(
                {"campaign": "week_ahead", "reason": "no_events_in_horizon"}
            )

    # --- Tuesday Free Community Meditation (4pm CT dedicated post) ---
    tm_cfg = (cfg.get("campaigns") or {}).get("tuesday_meditation") or {}
    if tm_cfg.get("enabled", True):
        if day.weekday() != 1:
            skipped_drafts.append(
                {"campaign": "tuesday_meditation", "reason": "not_tuesday"}
            )
        elif schedule.is_tuesday_meditation_holiday(day):
            skipped_drafts.append(
                {
                    "campaign": "tuesday_meditation",
                    "reason": "holiday_skip",
                    "holiday": schedule.tuesday_meditation_holiday_name(day),
                    "date": day.isoformat(),
                }
            )
        elif slot_hold("tuesday_meditation", day):
            skipped_drafts.append(_hold_skip(slot_hold("tuesday_meditation", day)))
        else:
            day_with_med = classify.ensure_tuesday_community_meditation(
                classify.events_on_day(events, day),
                day,
            )
            med_events = [
                e for e in day_with_med if classify.is_community_meditation(e)
            ]
            if not med_events:
                skipped_drafts.append(
                    {
                        "campaign": "tuesday_meditation",
                        "reason": "meditation_missing",
                    }
                )
            else:
                img = images.plan_image(med_events, "tuesday_meditation", day=day)
                if _image_never_reuse_blocked(img):
                    skipped_drafts.append(
                        {
                            "campaign": "tuesday_meditation",
                            "reason": "image_never_reuse_blocked",
                            "detail": getattr(img, "recommendation", "") or "",
                        }
                    )
                    img = None
                sched = schedule.schedule_tuesday_meditation(day)
                tm_platforms = campaign_platforms("tuesday_meditation")
                tm_created = 0
                if img is not None:
                    for platform in tm_platforms:
                        cap = captions.caption_tuesday_meditation(platform, day)
                        draft = _make_draft(
                            campaign="tuesday_meditation",
                            platform=platform,
                            date_key=day.isoformat(),
                            events=med_events,
                            caption=cap,
                            image=img,
                            sched=sched,
                            notes=notes_base
                            + [
                                "tuesday_4pm_meditation",
                                f"image_rule:{img.rule}",
                            ],
                        )
                        if draft:
                            if tm_cfg.get("auto_publish") and not is_paused():
                                draft = _auto_ready_for_publish(draft["id"])
                            created.append(draft)
                            tm_created += 1
                        else:
                            skipped_drafts.append(
                                {
                                    "campaign": "tuesday_meditation",
                                    "platform": platform,
                                    "reason": "duplicate_or_override",
                                }
                            )
                if tm_created and img and img.url:
                    images.record_image_use(
                        day=day,
                        url=img.url,
                        rule=str(img.rule or img.source),
                        campaign="tuesday_meditation",
                    )

    # --- Spotlights + reminders ---
    if cfg["campaigns"]["spotlight"].get("enabled", True):
        for ev in classify.spotlight_candidates(events, on=day):
            img = images.plan_image([ev], "spotlight")
            # initial spotlight (extra=initial)
            sched0 = schedule.schedule_spotlight(ev, days_before=None)
            for platform in campaign_platforms("spotlight"):
                cap = captions.caption_spotlight(ev, platform, reminder_day=None)
                draft = _make_draft(
                    campaign="spotlight",
                    platform=platform,
                    date_key=ev.start_date[:10],
                    events=[ev],
                    caption=cap,
                    image=img,
                    sched=sched0,
                    extra_fp="initial",
                    notes=notes_base + ["special_event_spotlight"],
                )
                if draft:
                    created.append(draft)
                else:
                    skipped_drafts.append(
                        {
                            "campaign": "spotlight",
                            "platform": platform,
                            "event_id": ev.id,
                            "reason": "duplicate_or_override",
                        }
                    )

            for offset in schedule.reminder_offsets():
                from .ingest import parse_tec_datetime

                start = parse_tec_datetime(ev.start_date)
                if not start:
                    continue
                # only create reminder drafts whose recommended day is today or future
                rem_day = start.date() - timedelta(days=offset)
                if rem_day < day:
                    continue
                sched_r = schedule.schedule_spotlight(ev, days_before=offset)
                for platform in campaign_platforms("spotlight"):
                    cap = captions.caption_spotlight(ev, platform, reminder_day=offset)
                    draft = _make_draft(
                        campaign="spotlight",
                        platform=platform,
                        date_key=ev.start_date[:10],
                        events=[ev],
                        caption=cap,
                        image=img,
                        sched=sched_r,
                        extra_fp=f"reminder-{offset}",
                        notes=notes_base + [f"reminder_{offset}d"],
                    )
                    if draft:
                        created.append(draft)

    return {
        "ok": True,
        "as_of": day.isoformat(),
        "morning_event_day": event_day.isoformat() if today_cfg.get("enabled", True) else None,
        "morning_flyer_day": flyer_day.isoformat() if today_cfg.get("enabled", True) else None,
        "morning_campaign_word": schedule.morning_campaign_word(
            flyer_day=flyer_day,
            publish_day=day,
            prebranded=False,
        )
        if today_cfg.get("enabled", True)
        else None,
        "source": source_used,
        "events_considered": len(events_raw),
        "events_valid": len(events),
        "events_skipped": skipped,
        "drafts_created": len(created),
        "drafts": [{"id": d["id"], "campaign": d["campaign"], "platform": d["platform"], "fingerprint": d["fingerprint"]} for d in created],
        "draft_skips": skipped_drafts,
        "phase": phase(),
        "paused": is_paused(),
        "morning_flyers": {
            "needs_upload": list((flyer_ensure or {}).get("needs_upload") or []),
            "ensured": [
                {
                    "day": r.get("day"),
                    "action": r.get("action"),
                    "reason": r.get("reason"),
                    "needs_upload": r.get("needs_upload"),
                }
                for r in ((flyer_ensure or {}).get("results") or [])
            ],
        },
    }


def approve(draft_id: str) -> Dict[str, Any]:
    """Approve for review queue. Phase 1 never schedules or publishes."""
    d = store.update_draft(
        draft_id,
        status="approved",
        approval_status="approved",
        reviewed_at=_now_iso(),
    )
    # Hard gate: Phase 1 never publishes, even after approval
    allowed, reason = publish_allowed()
    if not allowed:
        d = store.update_draft(
            draft_id,
            publish_blocked_reason=reason,
            notes=list(d.get("notes") or []) + [f"Approved but not published: {reason}"],
        )
    elif phase() < 2:
        # Belt-and-suspenders if control state is inconsistent
        d = store.update_draft(
            draft_id,
            publish_blocked_reason="phase_1_drafts_only",
            notes=list(d.get("notes") or []) + ["Approved but not published: phase_1_drafts_only"],
        )
    return d


def reject(draft_id: str, reason: str = "") -> Dict[str, Any]:
    return store.update_draft(
        draft_id,
        status="rejected",
        approval_status="rejected",
        reviewed_at=_now_iso(),
        notes=list(store.get_draft(draft_id).get("notes") or []) + ([reason] if reason else []),
    )
