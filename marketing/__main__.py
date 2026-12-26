"""CLI: python3 -m marketing <command>"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from . import control, pipeline, store
from .paths import ensure_dirs


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main(argv: Optional[List[str]] = None) -> int:
    ensure_dirs()
    parser = argparse.ArgumentParser(
        prog="python3 -m marketing",
        description="Sacred Ground Marketing Autopilot v1",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Generate draft batch from WordPress events")
    p_run.add_argument(
        "--source",
        choices=["auto", "live", "live-strict", "cache", "fixture"],
        default="auto",
        help="Event source. Automations must use live-strict (fail hard, no stale cache).",
    )

    p_list = sub.add_parser("list", help="List drafts")
    p_list.add_argument("--status", default=None)

    p_show = sub.add_parser("show", help="Show one draft")
    p_show.add_argument("draft_id")

    p_approve = sub.add_parser("approve", help="Approve a draft (Phase 1: no publish)")
    p_approve.add_argument("draft_id")

    p_reject = sub.add_parser("reject", help="Reject a draft")
    p_reject.add_argument("draft_id")
    p_reject.add_argument("--reason", default="")

    sub.add_parser("pause", help="Pause autopilot (blocks schedule/publish)")
    sub.add_parser("resume", help="Resume autopilot")

    p_phase = sub.add_parser("set-phase", help="Set phase 1|2|3")
    p_phase.add_argument("phase", type=int)

    p_skip = sub.add_parser("skip", help="Manual override: skip a fingerprint")
    p_skip.add_argument("--fingerprint", required=True)
    p_skip.add_argument("--reason", default="manual_override")

    sub.add_parser(
        "publish-today",
        help="Schedule/publish morning (today + tomorrow) drafts via Zernio",
    )
    sub.add_parser(
        "publish-afternoon-spotlight",
        help="Schedule/publish afternoon spotlight drafts via Zernio (default 5pm CT)",
    )
    sub.add_parser(
        "publish-week-ahead",
        help="Schedule/publish week-ahead drafts via Zernio (needs ZERNIO_API_KEY)",
    )
    sub.add_parser(
        "publish-tuesday-meditation",
        help="Schedule/publish Tuesday meditation drafts via Zernio (needs ZERNIO_API_KEY)",
    )
    sub.add_parser(
        "reels-status",
        help="HeyGen daily Reels readiness + dry plan (IG+FB; does NOT publish)",
    )

    p_flyers = sub.add_parser(
        "generate-morning-flyers",
        help=(
            "Prebuild Cheryl-style morning flyers for the next N Chicago days "
            "(local render + config; upload URLs via MCP when needed)"
        ),
    )
    p_flyers.add_argument(
        "--days",
        type=int,
        default=7,
        help="Number of days starting from start day America/Chicago (default 7)",
    )
    p_flyers.add_argument(
        "--start-offset",
        type=int,
        default=0,
        help=(
            "Days after today to begin (0=today). "
            "Morning automation uses 1 so the flyer matches tomorrow's events."
        ),
    )
    p_flyers.add_argument(
        "--source",
        choices=["auto", "live", "live-strict", "cache", "fixture"],
        default="cache",
        help="Event source for flyer content (default cache)",
    )
    p_flyers.add_argument(
        "--force",
        action="store_true",
        help="Regenerate even when a flyer entry already exists",
    )
    p_flyers.add_argument(
        "--set-url",
        nargs=2,
        metavar=("DATE", "URL"),
        help="Register a public WP URL for an existing day (YYYY-MM-DD URL)",
    )
    p_flyers.add_argument(
        "--platform",
        choices=["facebook", "instagram"],
        default="facebook",
        help="Platform for --set-url (facebook→url, instagram→url_instagram)",
    )
    p_flyers.add_argument(
        "--media-id",
        type=int,
        default=None,
        help="Optional media_id when using --set-url",
    )

    p_lw = sub.add_parser(
        "living-world-layers",
        help="Living Worlds layer repo — init manifests, validate, sync to Remotion",
    )
    p_lw_sub = p_lw.add_subparsers(dest="lw_cmd", required=True)
    p_lw_init = p_lw_sub.add_parser("init", help="Create manifests + prompts for concept(s)")
    p_lw_init.add_argument("style_id", nargs="?", default=None, help="One style id or omit for all 20")
    p_lw_init.add_argument("--force", action="store_true", help="Overwrite manifests/prompts")
    p_lw_init.add_argument("--all", action="store_true", help="Init all concepts (default when no style_id)")
    p_lw_sub.add_parser("status", help="Print layer index (scene + layer counts)")
    p_lw_sub.add_parser("validate", help="Validate all concepts have scene + required layers")
    p_lw_sub.add_parser("sync", help="Copy assets → remotion/public/layers/")
    p_lw_pending = p_lw_sub.add_parser("pending-scenes", help="List concepts missing scene-raw.png")
    p_lw_reg = p_lw_sub.add_parser("register-scene", help="Register a scene-raw PNG for a concept")
    p_lw_reg.add_argument("style_id")
    p_lw_reg.add_argument("source_path")

    p_ready = sub.add_parser(
        "check-slot-readiness",
        help="Fail-closed: next N days of planned afternoon themes must have plates",
    )
    p_ready.add_argument(
        "--days",
        type=int,
        default=7,
        help="Chicago days to scan (default 7)",
    )
    p_ready.add_argument(
        "--start",
        default=None,
        help="YYYY-MM-DD start (default today America/Chicago)",
    )

    p_cine = sub.add_parser(
        "cinematic-morning",
        help="Cinematic Morning Engine: status, readiness, Jan 6 experimental animatic. Does not publish.",
    )
    p_cine.add_argument(
        "cine_cmd",
        choices=["status", "ffmpeg-check", "readiness", "jan6-animatic", "jan6-v2", "jan6-v3", "poc-local", "library", "cost"],
    )
    p_cine.add_argument("--days", type=int, default=7)
    p_cine.add_argument("--start", default=None, help="YYYY-MM-DD start for readiness")

    sub.add_parser("status", help="Show pause/phase/counts")
    sub.add_parser("review", help="Human-readable review queue for Phase 1")
    sub.add_parser("version", help="Print version")

    args = parser.parse_args(argv)

    if args.cmd == "version":
        _print({"service": "sacred-ground-marketing-autopilot", "version": __version__})
        return 0

    if args.cmd == "check-slot-readiness":
        from datetime import date as date_cls

        from . import slot_readiness

        start = date_cls.fromisoformat(args.start) if args.start else None
        result = slot_readiness.check_range(days=args.days, start=start)
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "status":
        drafts = store.list_drafts()
        by = {}
        for d in drafts:
            by[d.get("status")] = by.get(d.get("status"), 0) + 1
        _print(
            {
                "control": control.load_control(),
                "draft_counts": by,
                "total_drafts": len(drafts),
                "posted_fingerprints": len(store.load_posted().get("fingerprints") or {}),
            }
        )
        return 0

    if args.cmd == "review":
        drafts = store.list_drafts(status="draft")
        print(f"Phase {control.phase()} · paused={control.is_paused()} · {len(drafts)} drafts pending\n")
        for d in drafts:
            titles = ", ".join(e.get("title", "?") for e in (d.get("events") or [])[:4])
            print(f"[{d['campaign']}/{d['platform']}] {d['id']}")
            print(f"  events: {titles}")
            print(f"  image:  {d['image'].get('source')} — {d['image'].get('recommendation')}")
            print(f"  sched:  {d['schedule_recommendation'].get('recommended_at')}")
            print(f"  block:  {d.get('publish_blocked_reason')}")
            hook = (d.get("caption") or {}).get("hook") or ""
            print(f"  hook:   {hook}")
            print()
        print("Approve: python3 -m marketing approve DRAFT_ID")
        print("Nothing publishes in Phase 1.")
        return 0

    if args.cmd == "run":
        result = pipeline.generate_batch(source=args.source)
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "list":
        _print(store.list_drafts(status=args.status))
        return 0

    if args.cmd == "show":
        d = store.get_draft(args.draft_id)
        if not d:
            print(f"Unknown draft: {args.draft_id}", file=sys.stderr)
            return 1
        _print(d)
        return 0

    if args.cmd == "approve":
        _print(pipeline.approve(args.draft_id))
        return 0

    if args.cmd == "reject":
        _print(pipeline.reject(args.draft_id, reason=args.reason))
        return 0

    if args.cmd == "pause":
        _print(control.pause())
        return 0

    if args.cmd == "resume":
        _print(control.resume())
        return 0

    if args.cmd == "set-phase":
        _print(control.set_phase(args.phase))
        return 0

    if args.cmd == "skip":
        store.skip_fingerprint(args.fingerprint, args.reason)
        _print({"ok": True, "fingerprint": args.fingerprint, "reason": args.reason})
        return 0

    if args.cmd == "publish-today":
        from . import publish

        result = publish.publish_today_drafts()
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "publish-afternoon-spotlight":
        from . import publish

        result = publish.publish_afternoon_spotlight_drafts()
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "publish-week-ahead":
        from . import publish

        result = publish.publish_week_ahead_drafts()
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "publish-tuesday-meditation":
        from . import publish

        result = publish.publish_tuesday_meditation_drafts()
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "reels-status":
        from . import reels

        _print(
            {
                "readiness": reels.readiness(),
                "plan": reels.plan_daily_reel(),
            }
        )
        return 0

    if args.cmd == "generate-morning-flyers":
        from datetime import date as date_cls

        from . import morning_flyers as mf

        if args.set_url:
            day_s, url = args.set_url
            entry = mf.set_flyer_url(
                date_cls.fromisoformat(day_s),
                url,
                media_id=args.media_id,
                platform=getattr(args, "platform", "facebook") or "facebook",
            )
            _print({"ok": True, "day": day_s, "platform": args.platform, "entry": entry})
            return 0

        from datetime import timedelta

        from .ingest import today_local

        src = "live" if args.source == "live-strict" else args.source
        start = today_local() + timedelta(days=int(getattr(args, "start_offset", 0) or 0))
        result = mf.ensure_flyers_for_range(
            days=args.days, start=start, source=src, force=args.force
        )
        _print(result)
        return 0 if result.get("ok") else 1

    if args.cmd == "cinematic-morning":
        from datetime import date as date_cls

        from .cinematic.cost import monthly_cost_scenarios, spend_limits
        from .cinematic.engine import engine_status
        from .cinematic.ffmpeg_runtime import discover_ffmpeg
        from .cinematic.jan6 import build_animatic
        from .cinematic.readiness import readiness_report

        if args.cine_cmd == "status":
            _print(engine_status())
            return 0
        if args.cine_cmd == "ffmpeg-check":
            _print(discover_ffmpeg())
            return 0 if discover_ffmpeg().get("ok") else 1
        if args.cine_cmd == "readiness":
            start = date_cls.fromisoformat(args.start) if args.start else None
            _print(readiness_report(days=args.days, start=start))
            return 0
        if args.cine_cmd == "jan6-animatic":
            _print(build_animatic())
            return 0
        if args.cine_cmd == "jan6-v2":
            from .cinematic.jan6_v2 import build_v2

            _print(build_v2())
            return 0
        if args.cine_cmd == "jan6-v3":
            from .cinematic.jan6_v3 import build_v3

            _print(build_v3())
            return 0
        if args.cine_cmd == "poc-local":
            from .cinematic.poc_local import build_all

            _print(build_all())
            return 0
        if args.cine_cmd == "library":
            from .cinematic.catalog_jan6 import build_jan6_library

            library = build_jan6_library()
            _print({"ok": True, "asset_count": len(library.get("assets") or [])})
            return 0
        if args.cine_cmd == "cost":
            _print({"limits": spend_limits(), "scenarios": monthly_cost_scenarios()})
            return 0
        return 1

    if args.cmd == "living-world-layers":
        from . import living_worlds_layers as lwl

        if args.lw_cmd == "init":
            if args.style_id:
                _print(lwl.init_concept(args.style_id, force=args.force))
            else:
                _print(lwl.init_all(force=args.force))
            return 0
        if args.lw_cmd == "status":
            lwl.write_index()
            from .paths import read_json
            import os

            idx = read_json(os.path.join(lwl.LAYERS_DATA, "index.json"), {})
            _print(idx)
            return 0
        if args.lw_cmd == "validate":
            result = lwl.validate_all()
            _print(result)
            return 0 if result.get("ok") else 1
        if args.lw_cmd == "sync":
            _print(lwl.sync_all())
            return 0
        if args.lw_cmd == "pending-scenes":
            _print({"pending": lwl.list_pending_scenes()})
            return 0
        if args.lw_cmd == "register-scene":
            _print(lwl.register_scene_raw(args.style_id, args.source_path))
            return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
