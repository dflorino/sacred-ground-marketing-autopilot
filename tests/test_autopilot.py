from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

# Isolate draft/state dirs for tests
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


_PATH_GLOBALS = (
    "DATA_DIR",
    "DRAFTS_DIR",
    "STATE_DIR",
    "AUDIT_DIR",
    "CONTROL_PATH",
    "POSTED_PATH",
    "OVERRIDES_PATH",
    "FIXTURES_DIR",
)


def _isolate_flyers(case: unittest.TestCase, tmpdir: str) -> str:
    """Point flyer config, flyer output, and image usage at a temp copy."""
    from marketing import images as images_mod
    from marketing import morning_flyers as mf

    saved = (mf.FLYERS_PATH, mf.ASSETS_DIR, images_mod.IMAGE_USAGE_PATH)

    def restore() -> None:
        mf.FLYERS_PATH, mf.ASSETS_DIR, images_mod.IMAGE_USAGE_PATH = saved
        images_mod.morning_flyers.cache_clear()

    case.addCleanup(restore)
    flyers_src = os.path.join(ROOT, "config", "morning_flyers.json")
    flyers_path = os.path.join(tmpdir, "morning_flyers.json")
    if os.path.isfile(flyers_src):
        shutil.copy2(flyers_src, flyers_path)
    else:
        with open(flyers_path, "w", encoding="utf-8") as fh:
            fh.write('{"prebranded_default": true, "flyers": {}}\n')
    mf.FLYERS_PATH = flyers_path
    mf.ASSETS_DIR = os.path.join(tmpdir, "assets")
    os.makedirs(mf.ASSETS_DIR, exist_ok=True)
    images_mod.IMAGE_USAGE_PATH = os.path.join(tmpdir, "image_usage.json")
    images_mod.morning_flyers.cache_clear()
    return flyers_path


def _campaign_platforms(campaign: str) -> set:
    from marketing.paths import settings

    cfg = settings()
    camp = (cfg.get("campaigns") or {}).get(campaign) or {}
    return set(camp.get("platforms") or cfg.get("platforms") or [])


class AutopilotTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.mkdtemp(prefix="sgma-test-")
        self.addCleanup(shutil.rmtree, self._tmpdir, True)
        import marketing.paths as paths

        self.paths = paths
        saved_paths = {name: getattr(paths, name) for name in _PATH_GLOBALS}

        def restore_paths() -> None:
            for name, value in saved_paths.items():
                setattr(paths, name, value)

        self.addCleanup(restore_paths)
        paths.DATA_DIR = self._tmpdir
        paths.DRAFTS_DIR = os.path.join(self._tmpdir, "drafts")
        paths.STATE_DIR = os.path.join(self._tmpdir, "state")
        paths.AUDIT_DIR = os.path.join(self._tmpdir, "audit")
        paths.CONTROL_PATH = os.path.join(paths.STATE_DIR, "control.json")
        paths.POSTED_PATH = os.path.join(paths.STATE_DIR, "posted.json")
        paths.OVERRIDES_PATH = os.path.join(paths.STATE_DIR, "overrides.json")
        # keep fixtures from real project
        paths.FIXTURES_DIR = os.path.join(ROOT, "data", "fixtures")
        paths.settings.cache_clear()
        paths.voice.cache_clear()
        from marketing import meditation as meditation_mod
        from marketing import morning_flyers as mf

        meditation_mod.clear_meditation_hosts_cache()
        paths.ensure_dirs()

        # Isolate morning flyer config/assets so ensure-if-missing never
        # writes into the real repo config during tests.
        self._mf = mf
        self._mf_path = _isolate_flyers(self, self._tmpdir)

    def _drop_flyers(self, *days: str) -> None:
        from marketing import images

        data = self._mf.load_flyers_config()
        for day in days:
            data.setdefault("flyers", {}).pop(day, None)
        self._mf.save_flyers_config(data)
        images.morning_flyers.cache_clear()

    def _keep_only_flyers(self, *days: str) -> None:
        from marketing import images

        data = self._mf.load_flyers_config()
        flyers = data.get("flyers") or {}
        data["flyers"] = {d: flyers[d] for d in days if d in flyers}
        self._mf.save_flyers_config(data)
        images.morning_flyers.cache_clear()

    def _add_approved_flyer(self, *days: str) -> None:
        from unittest.mock import patch

        from marketing import images

        if not getattr(self, "_sample_urls_patched", False):
            real = self._mf.image_url_is_banned_mystic_navy_pil

            def detector(url, *args, **kwargs):
                if str(url or "").startswith("https://example.com/"):
                    return False
                return real(url, *args, **kwargs)

            patcher = patch.object(self._mf, "image_url_is_banned_mystic_navy_pil", detector)
            patcher.start()
            self.addCleanup(patcher.stop)
            self._sample_urls_patched = True

        data = self._mf.load_flyers_config()
        for day in days:
            data.setdefault("flyers", {})[day] = {
                "label": f"Sample flyer {day}",
                "covers": [],
                "url": f"https://example.com/sg-morning-flyer-{day}-sample.jpg",
                "prebranded": True,
                "pride_baked_in": True,
                "founder_approved": True,
                "status": "founder_approved",
                "do_not_remake": True,
            }
        self._mf.save_flyers_config(data)
        images.morning_flyers.cache_clear()

    def test_filter_drops_old_missing_link_excluded(self) -> None:
        from marketing.ingest import load_fixture_events
        from marketing import classify

        events = load_fixture_events()
        kept, skipped = classify.filter_valid(events, on=date(2026, 7, 9))
        reasons = {s["reason"] for s in skipped}
        self.assertIn("old_event", reasons)
        self.assertIn("missing_link", reasons)
        self.assertIn("excluded_title", reasons)
        ids = {e.id for e in kept}
        self.assertIn(901, ids)
        self.assertIn(902, ids)
        self.assertIn(907, ids)  # Free Community Meditation must not be title-excluded
        self.assertNotIn(905, ids)
        self.assertNotIn(906, ids)
        self.assertNotIn(908, ids)  # Internal Closed Training — intentional exclude

    def test_tuesday_today_always_includes_community_meditation(self) -> None:
        """Founder rule: Tuesday Today lineup always lists community meditation."""
        from marketing import classify
        from marketing.models import Event

        tuesday = date(2026, 8, 4)  # Tuesday
        amber = Event(
            id=24175,
            title="Amber | Customized Therapeutic Massage Sessions",
            start_date="2026-08-04 12:00:00",
            end_date="2026-08-04 17:00:00",
            url="https://shopsacredground.com/book/amber/",
            cost="$2 – $166",
        )
        meditation = Event(
            id=21516,
            title="Free Community Meditation",
            start_date="2026-08-04 19:00:00",
            end_date="2026-08-04 20:00:00",
            url="https://shopsacredground.com/event/free-community-meditation-2/",
            cost="Free",
        )
        kept, skipped = classify.filter_valid([amber, meditation], on=tuesday)
        self.assertFalse(any(s["reason"] == "excluded_title" for s in skipped))
        today = classify.events_on_day(kept, tuesday)
        self.assertTrue(any(classify.is_community_meditation(e) for e in today))
        self.assertEqual({e.id for e in today}, {24175, 21516})

        # TEC omit → stub inject
        kept2, _ = classify.filter_valid([amber], on=tuesday)
        today2 = classify.events_on_day(kept2, tuesday)
        self.assertTrue(any(classify.is_community_meditation(e) for e in today2))
        self.assertTrue(any(e.id == 0 for e in today2))  # configured stub id

        # Caption cap must not drop evening meditation
        crowded = [
            Event(
                id=i,
                title=f"Session {i}",
                start_date=f"2026-08-04 {10 + i}:00:00",
                end_date=f"2026-08-04 {11 + i}:00:00",
                url=f"https://shopsacredground.com/event/{i}/",
            )
            for i in range(1, 8)
        ] + [meditation]
        kept3, _ = classify.filter_valid(crowded, on=tuesday)
        capped = classify.cap_events(classify.events_on_day(kept3, tuesday), limit=6)
        self.assertLessEqual(len(capped), 6)
        self.assertTrue(any(classify.is_community_meditation(e) for e in capped))

        # Week-ahead horizon that includes a Tuesday gets meditation too
        ahead = classify.ensure_meditation_in_horizon([], date(2026, 8, 4), days=1)
        self.assertEqual(len(ahead), 1)
        self.assertTrue(classify.is_community_meditation(ahead[0]))
        self.assertEqual(ahead[0].start_date, "2026-08-04 19:00:00")

    def test_afternoon_skips_tuesday_meditation_and_not_sacred_stillness(self) -> None:
        from datetime import datetime
        from zoneinfo import ZoneInfo

        from marketing import classify
        from marketing.models import Event

        tuesday = date(2026, 9, 22)
        equinox = Event(
            id=12750,
            title="Equinox Meditation with Melissa – Free Community Event",
            start_date="2026-09-22 19:00:00",
            end_date="2026-09-22 20:00:00",
            url="https://shopsacredground.com/event/meditation-free-community-event-6/",
            cost="Free",
        )
        rose = Event(
            id=25505,
            title="Ankh Lifeforce Alignment Reiki with Rose",
            start_date="2026-09-23 12:00:00",
            end_date="2026-09-23 17:00:00",
            url="https://shopsacredground.com/book/rose/",
            cost="$99",
        )
        stillness = Event(
            id=28082,
            title="Sacred Stillness: A Women’s Circle for Meditation, Reflection & Connection",
            start_date="2026-09-23 19:00:00",
            end_date="2026-09-23 20:00:00",
            url="https://shopsacredground.com/book-tina-stillness/",
            cost="Love Donation",
        )
        self.assertTrue(classify.is_community_meditation(equinox))
        self.assertFalse(classify.is_community_meditation(stillness))
        self.assertFalse(classify.is_community_meditation(rose))
        pick = classify.pick_afternoon_spotlight(
            [equinox, rose, stillness],
            tuesday,
            after=datetime(2026, 9, 22, 17, 0, tzinfo=ZoneInfo("America/Chicago")),
        )
        self.assertIsNotNone(pick)
        self.assertEqual(pick.id, 28082)

    def test_afternoon_plate_spotlight_event_id_wins_over_tomorrow(self) -> None:
        """Founder leftover plate pins Robert, not tomorrow's Reiki Share."""
        from datetime import datetime
        from zoneinfo import ZoneInfo

        from marketing import classify, pipeline
        from marketing.models import Event

        robert = Event(
            id=23965,
            title="Keeper of the Cards: Robert",
            start_date="2026-11-14 15:00:00",
            end_date="2026-11-14 19:30:00",
            url="https://shopsacredground.com/book/robert/",
        )
        reiki = Event(
            id=23844,
            title="Reiki Share Free Community Event",
            start_date="2026-11-15 15:00:00",
            end_date="2026-11-15 17:00:00",
            url="https://shopsacredground.com/event/reiki-share-free-community-event-6/",
            cost="Free",
        )
        picked = classify.pick_afternoon_spotlight(
            [robert, reiki],
            date(2026, 11, 14),
            after=datetime(2026, 11, 14, 16, 5, tzinfo=ZoneInfo("America/Chicago")),
        )
        self.assertEqual(picked.id, 23844)
        pinned = pipeline._apply_plate_spotlight_event(
            [robert, reiki],
            {"spotlight_event_id": 23965, "caption_opener": "The cards are out until 7:30."},
            picked,
        )
        self.assertEqual(pinned.id, 23965)
        unchanged = pipeline._apply_plate_spotlight_event(
            [robert, reiki],
            {"caption_opener": "The cards are out until 7:30."},
            picked,
        )
        self.assertEqual(unchanged.id, 23844)

    def test_afternoon_plate_clones_ended_series_occurrence(self) -> None:
        """Sherry 12–1 is gone from TEC at 4pm; clone next week's class onto today."""
        from marketing import pipeline
        from marketing.models import Event

        next_week = Event(
            id=24169,
            title="Tai Chi Gung with Sherry Gurley",
            start_date="2026-12-10 12:00:00",
            end_date="2026-12-10 13:00:00",
            url="https://shopsacredground.com/sherry/",
        )
        renee = Event(
            id=28873,
            title="Reiki with Renee Free Community Appointments (love Donations)",
            start_date="2026-12-03 17:00:00",
            end_date="2026-12-03 20:00:00",
            url="https://shopsacredground.com/book/renee/",
        )
        pinned = pipeline._apply_plate_spotlight_event(
            [renee, next_week],
            {
                "spotlight_event_id": 24167,
                "event_url": "https://shopsacredground.com/sherry/",
                "label": "Sherry · Tai Chi",
                "caption_opener": "This is the form.",
            },
            renee,
            day=date(2026, 12, 3),
        )
        self.assertEqual(pinned.id, 24167)
        self.assertEqual(pinned.title, "Tai Chi Gung with Sherry Gurley")
        self.assertEqual(pinned.start_date, "2026-12-03 12:00:00")
        self.assertEqual(pinned.end_date, "2026-12-03 13:00:00")
        self.assertEqual(pinned.url, "https://shopsacredground.com/sherry/")

    def test_afternoon_visit_plate_without_event_id_stays_brand_visit(self) -> None:
        """Sunday oil plate: no pinned host, do not caption Monday's reader."""
        from datetime import datetime
        from zoneinfo import ZoneInfo

        from marketing import classify, pipeline
        from marketing.models import Event

        lisa = Event(
            id=28100,
            title="Lisa Maria Intuitive Tarot and Somatic Healing",
            start_date="2026-12-07 12:00:00",
            end_date="2026-12-07 18:00:00",
            url="https://shopsacredground.com/book/lisa-maria/",
        )
        picked = classify.pick_afternoon_spotlight(
            [lisa],
            date(2026, 12, 6),
            after=datetime(2026, 12, 6, 16, 5, tzinfo=ZoneInfo("America/Chicago")),
        )
        self.assertEqual(picked.id, 28100)
        visit = pipeline._apply_plate_spotlight_event(
            [lisa],
            {"caption_opener": "The oil is still going."},
            picked,
            day=date(2026, 12, 6),
        )
        self.assertIsNone(visit)

    def test_generate_batch_creates_today_week_spotlight(self) -> None:
        from marketing import pipeline, store

        as_of = datetime(2026, 7, 9, 8, 0, tzinfo=ZoneInfo("America/Chicago"))
        self._add_approved_flyer("2026-07-09", "2026-07-10")
        result = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertTrue(result["ok"])
        self.assertGreaterEqual(result["drafts_created"], 4)
        campaigns = {d["campaign"] for d in result["drafts"]}
        self.assertIn("today", campaigns)
        self.assertIn("week", campaigns)
        self.assertIn("spotlight", campaigns)
        platforms = {d["platform"] for d in result["drafts"] if d["campaign"] == "today"}
        self.assertEqual(platforms, _campaign_platforms("today"))

        # no duplicates on second run
        result2 = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertEqual(result2["drafts_created"], 0)

        # captions have links and brand voice
        drafts = store.list_drafts()
        today_fb = next(d for d in drafts if d["campaign"] == "today" and d["platform"] == "facebook")
        self.assertIn("Sacred Ground", today_fb["caption"]["text"])
        self.assertTrue(today_fb["links"])
        self.assertEqual(today_fb["approval_status"], "pending")
        self.assertEqual(today_fb["publish_blocked_reason"], "phase_1_drafts_only")

    def test_approve_does_not_publish_phase1(self) -> None:
        from marketing import pipeline, store, control

        as_of = datetime(2026, 7, 9, 8, 0, tzinfo=ZoneInfo("America/Chicago"))
        pipeline.generate_batch(source="fixture", as_of=as_of)
        d = store.list_drafts()[0]
        out = pipeline.approve(d["id"])
        self.assertEqual(out["approval_status"], "approved")
        self.assertEqual(out["publish_blocked_reason"], "phase_1_drafts_only")
        self.assertEqual(control.phase(), 1)

    def test_live_strict_fails_without_creating_drafts(self) -> None:
        from marketing import pipeline, store
        from unittest.mock import patch

        with patch("marketing.pipeline.load_events", side_effect=RuntimeError("TEC fetch failed")):
            result = pipeline.generate_batch(source="live-strict")
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"], "wordpress_refresh_failed")
        self.assertEqual(result["drafts_created"], 0)
        self.assertEqual(store.list_drafts(), [])

    def test_reviewed_draft_not_overwritten_or_recreated(self) -> None:
        from marketing import pipeline, store

        as_of = datetime(2026, 7, 9, 8, 0, tzinfo=ZoneInfo("America/Chicago"))
        self._add_approved_flyer("2026-07-09", "2026-07-10")
        pipeline.generate_batch(source="fixture", as_of=as_of)
        d = next(x for x in store.list_drafts() if x["campaign"] == "today" and x["platform"] == "facebook")
        original_caption = d["caption"]["text"]
        pipeline.approve(d["id"])

        # Second run must not recreate fingerprint
        result2 = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertEqual(result2["drafts_created"], 0)

        # Content overwrite refused
        with self.assertRaises(PermissionError):
            store.update_draft(d["id"], caption={"text": "CHANGED", "hashtags": []})

        reloaded = store.get_draft(d["id"])
        self.assertEqual(reloaded["caption"]["text"], original_caption)
        self.assertEqual(reloaded["approval_status"], "approved")

    def test_pause_switch(self) -> None:
        from marketing import control

        control.pause("test")
        self.assertTrue(control.is_paused())
        allowed, reason = control.publish_allowed()
        self.assertFalse(allowed)
        self.assertEqual(reason, "autopilot_paused")
        control.resume()
        self.assertFalse(control.is_paused())

    def test_starred_title_is_featured(self) -> None:
        from marketing.ingest import load_fixture_events
        from marketing import classify

        events = load_fixture_events()
        fair = next(e for e in events if e.id == 901)
        fair = classify.enrich(fair)
        self.assertEqual(fair.title, "Holistic Fair")
        self.assertTrue(fair.featured)
        self.assertTrue(fair.is_special)

    def test_today_image_policy_and_empty_day_visit(self) -> None:
        from marketing import captions, control, images, pipeline, publish, store
        from marketing.models import Event

        # Isolate image usage ledger in temp state dir
        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()
        self._keep_only_flyers("2026-08-05", "2026-08-10")

        store_url = images.store_image_url()
        self.assertTrue(store_url.startswith("https://"))

        one = Event(
            id=1,
            title="Tina",
            start_date="2026-08-03 12:00:00",
            end_date="2026-08-03 17:00:00",
            url="https://shopsacredground.com/book/tina/",
            image_url="https://example.com/tina.jpg",
        )
        # Monday with single non-specialty event → featured photo
        plan = images.plan_image([one], "today", day=date(2026, 8, 3))
        self.assertEqual(plan.source, "event_featured")
        self.assertEqual(plan.url, "https://example.com/tina.jpg")

        # Tarot + massage multi-event → specialty (tarot/massage) before rotation
        multi = [
            Event(
                id=2,
                title="Tarot with Tina",
                start_date="2026-08-03 12:00:00",
                end_date="2026-08-03 17:00:00",
                url="https://shopsacredground.com/book/tina/",
            ),
            Event(
                id=3,
                title="Therapeutic Massage",
                start_date="2026-08-03 13:00:00",
                end_date="2026-08-03 15:00:00",
                url="https://shopsacredground.com/book/massage/",
            ),
        ]
        plan_m = images.plan_image(multi, "today", day=date(2026, 8, 3))
        self.assertEqual(plan_m.rule, "massage")  # rarer specialty beats common tarot
        self.assertTrue(plan_m.url)

        # Specialty tests use Sept dates (no date-keyed morning flyers).
        # Sound bath should use sound_healing pool (gong / bowls), not meditation
        sound = [
            Event(
                id=26,
                title="Gong Sound Bath",
                start_date="2026-09-07 19:00:00",
                end_date="2026-09-07 20:30:00",
                url="https://shopsacredground.com/events/gong/",
            ),
        ]
        plan_sound = images.plan_image(sound, "today", day=date(2026, 9, 7))
        self.assertEqual(plan_sound.rule, "sound_healing")
        sound_url = (plan_sound.url or "").lower()
        self.assertTrue(
            "gong" in sound_url or "sound-bowls" in sound_url,
            sound_url,
        )

        # Tarot + reflexology → reflexology (not tarot)
        tarot_ref = [
            Event(
                id=21,
                title="Intuitive Tarot",
                start_date="2026-08-04 12:00:00",
                end_date="2026-08-04 17:00:00",
                url="https://shopsacredground.com/book/tarot/",
            ),
            Event(
                id=22,
                title="Reflexology Session",
                start_date="2026-08-04 13:00:00",
                end_date="2026-08-04 15:00:00",
                url="https://shopsacredground.com/book/reflexology/",
            ),
        ]
        plan_tr = images.plan_image(tarot_ref, "today", day=date(2026, 8, 4))
        self.assertEqual(plan_tr.rule, "reflexology")
        self.assertTrue(plan_tr.url)

        # Reiki + chakra → chakra (not reiki)
        reiki_chakra = [
            Event(
                id=23,
                title="Reiki Healing",
                start_date="2026-09-02 12:00:00",
                end_date="2026-09-02 14:00:00",
                url="https://shopsacredground.com/book/reiki/",
            ),
            Event(
                id=24,
                title="Chakra Balancing",
                start_date="2026-09-02 15:00:00",
                end_date="2026-09-02 17:00:00",
                url="https://shopsacredground.com/book/chakra/",
            ),
        ]
        plan_rc = images.plan_image(reiki_chakra, "today", day=date(2026, 9, 2))
        self.assertEqual(plan_rc.rule, "chakra_healing")
        chakra_url = (plan_rc.url or "").lower()
        self.assertTrue(
            "chakra" in chakra_url,
            chakra_url,
        )

        # Tarot + sound bath / sonic fusion → sound_healing (not tarot)
        tarot_sound = [
            Event(
                id=31,
                title="Tarot with Tina",
                start_date="2026-09-07 12:00:00",
                end_date="2026-09-07 17:00:00",
                url="https://shopsacredground.com/book/tarot/",
            ),
            Event(
                id=32,
                title="Sonic Fusion Sound Bath",
                start_date="2026-09-07 19:00:00",
                end_date="2026-09-07 20:30:00",
                url="https://shopsacredground.com/events/sonic-fusion/",
            ),
        ]
        plan_ts = images.plan_image(tarot_sound, "today", day=date(2026, 9, 7))
        self.assertEqual(plan_ts.rule, "sound_healing")
        ts_url = (plan_ts.url or "").lower()
        self.assertTrue(
            "gong" in ts_url or "sound-bowls" in ts_url,
            ts_url,
        )

        # Tarot + reiki → reiki (reiki beats tarot when only those two)
        tarot_reiki = [
            Event(
                id=33,
                title="Intuitive Tarot",
                start_date="2026-09-08 12:00:00",
                end_date="2026-09-08 17:00:00",
                url="https://shopsacredground.com/book/tarot/",
            ),
            Event(
                id=34,
                title="Reiki Healing",
                start_date="2026-09-08 14:00:00",
                end_date="2026-09-08 16:00:00",
                url="https://shopsacredground.com/book/reiki/",
            ),
        ]
        plan_treiki = images.plan_image(tarot_reiki, "today", day=date(2026, 9, 8))
        self.assertEqual(plan_treiki.rule, "reiki")

        # Reiki + crystal class → crystal_healing (not reiki)
        reiki_crystal = [
            Event(
                id=35,
                title="Reiki Session",
                start_date="2026-09-09 12:00:00",
                end_date="2026-09-09 14:00:00",
                url="https://shopsacredground.com/book/reiki/",
            ),
            Event(
                id=36,
                title="Working with Crystals Workshop",
                start_date="2026-09-09 15:00:00",
                end_date="2026-09-09 17:00:00",
                url="https://shopsacredground.com/event/crystal-workshop/",
            ),
        ]
        plan_rcr = images.plan_image(reiki_crystal, "today", day=date(2026, 9, 9))
        self.assertEqual(plan_rcr.rule, "crystal_healing")
        self.assertTrue(plan_rcr.url)

        # Tarot & Runes linked event → runes specialty plate (not a mixed-day pair case)
        runes_day = [
            Event(
                id=25,
                title="Tina’s Tarot & Runes",
                start_date="2026-09-03 12:00:00",
                end_date="2026-09-03 17:00:00",
                url="https://shopsacredground.com/tina/",
            ),
        ]
        plan_runes = images.plan_image(runes_day, "today", day=date(2026, 9, 3))
        self.assertEqual(plan_runes.rule, "tarot_runes")
        self.assertIn("7347a0c3", plan_runes.url or "")

        # Multi-event with no specialty → rotation pool
        generic_multi = [
            Event(
                id=4,
                title="Crystal Browse Hour",
                start_date="2026-09-02 12:00:00",
                end_date="2026-09-02 14:00:00",
                url="https://shopsacredground.com/event/a/",
            ),
            Event(
                id=5,
                title="Tea & Chat",
                start_date="2026-09-02 15:00:00",
                end_date="2026-09-02 16:00:00",
                url="https://shopsacredground.com/event/b/",
            ),
        ]
        plan_r = images.plan_image(generic_multi, "today", day=date(2026, 9, 2))
        self.assertEqual(plan_r.rule, "multi_event_rotation")
        self.assertTrue(plan_r.url)

        # Tuesday override
        tue = images.plan_image([one], "today", day=date(2026, 8, 4))  # Tuesday
        self.assertEqual(tue.rule, "tuesday_daily")

        # Shaman / medium always
        shaman = images.plan_image(
            [
                Event(
                    id=6,
                    title="Andean Shaman Session",
                    start_date="2026-09-03 12:00:00",
                    end_date="2026-09-03 14:00:00",
                    url="https://shopsacredground.com/event/shaman/",
                )
            ],
            "today",
            day=date(2026, 9, 3),
        )
        self.assertEqual(shaman.rule, "shaman_medium")

        # Robert not two days in a row
        robert_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "ai_generated_Classic-playing-cards-fanned-o_1764775825.png"
        )
        images.record_image_use(
            day=date(2026, 9, 3), url=robert_url, rule="robert", campaign="today"
        )
        robert_ev = [
            Event(
                id=7,
                title="Readings with Robert",
                start_date="2026-09-04 12:00:00",
                end_date="2026-09-04 17:00:00",
                url="https://shopsacredground.com/event/robert/",
                image_url="https://example.com/robert.jpg",
            )
        ]
        robert_day2 = images.plan_image(robert_ev, "today", day=date(2026, 9, 4))
        self.assertNotEqual(robert_day2.url, robert_url)

        # Lifetime never-reuse on rotation
        images.record_image_use(
            day=date(2026, 9, 2),
            url=plan_r.url or "",
            rule="multi_event_rotation",
            campaign="today",
        )
        plan_r2 = images.plan_image(generic_multi, "today", day=date(2026, 9, 3))
        self.assertEqual(plan_r2.rule, "multi_event_rotation")
        self.assertNotEqual(plan_r2.url, plan_r.url)

        # Date-keyed finished flyer beats specialty on Aug 5.
        plan_flyer_day = images.plan_image(reiki_chakra, "today", day=date(2026, 8, 5))
        self.assertEqual(plan_flyer_day.rule, "morning_flyer")
        self.assertTrue(plan_flyer_day.prebranded)
        self.assertTrue(images.skip_brand_overlays(plan_flyer_day))

        # Date-keyed finished flyer wins even with no events that day.
        plan_flyer = images.plan_image([], "today", day=date(2026, 8, 10))
        self.assertEqual(plan_flyer.rule, "morning_flyer")
        self.assertTrue(plan_flyer.prebranded)
        self.assertIn("sg-morning-flyer-", plan_flyer.url or "")
        self.assertTrue(images.skip_brand_overlays(plan_flyer))

        # Empty non-Tuesday with no date flyer → store exterior (creative pack removed).
        plan_empty = images.plan_image([], "today", day=date(2026, 9, 2))
        self.assertEqual(plan_empty.rule, "store_exterior")
        self.assertTrue(plan_empty.url)
        self.assertNotIn("sg-morning-creative-", plan_empty.url or "")
        self.assertFalse(plan_empty.prebranded)

        visit = captions.caption_today_visit("facebook", date(2026, 8, 4))
        self.assertIn("cool and unusual", visit["text"].lower())
        sp = visit.get("social_proof") or {}
        pride = (
            (visit["text"] + " " + str(sp.get("claim") or "") + " " + str(sp.get("first_comment") or ""))
            .lower()
        )
        self.assertTrue(
            "chicagoland" in pride or "chicago" in pride,
            "visit caption should carry rotating shop-pride claim (caption and/or first comment)",
        )

        # Morning promotes tomorrow — pick a Wed whose Thursday has no fixture events
        # (and is not Tuesday, so no meditation stub).
        as_of = datetime(2026, 9, 2, 9, 0, tzinfo=ZoneInfo("America/Chicago"))
        self._add_approved_flyer("2026-09-03")
        result = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertTrue(result["ok"])
        today = [d for d in result["drafts"] if d["campaign"] == "today"]
        self.assertEqual({d["platform"] for d in today}, _campaign_platforms("today"))
        draft = store.get_draft(today[0]["id"])
        self.assertIn("empty_day_visit", draft.get("notes") or [])
        self.assertIn("event_day:2026-09-03", draft.get("notes") or [])
        self.assertTrue(draft["image"]["url"])

        control.set_phase(2)
        control.resume()
        result2 = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertEqual(result2["drafts_created"], 0)
        for d in store.list_drafts():
            if d["campaign"] == "today":
                store.update_draft(
                    d["id"],
                    status="approved",
                    approval_status="approved",
                    publish_blocked_reason=None,
                )
                ok, why = publish.can_schedule(store.get_draft(d["id"]))
                self.assertTrue(ok, why)
                payload = publish.schedule_payload(store.get_draft(d["id"]))
                self.assertTrue(payload["mediaItems"])

    def test_caption_event_blocks_are_spaced_and_scannable(self) -> None:
        """Multi-event Today + Week-Ahead captions: blank line between events, URL alone."""
        from marketing import captions
        from marketing.models import Event

        a = Event(
            id=1,
            title="Amber | Customized Therapeutic Massage Sessions",
            start_date="2026-08-04 12:00:00",
            end_date="2026-08-04 17:00:00",
            url="https://shopsacredground.com/book/amber/",
        )
        b = Event(
            id=2,
            title="Divine Insight Sessions with Janel: Akashic Records or Angel Card Readings",
            start_date="2026-08-04 13:00:00",
            end_date="2026-08-04 17:00:00",
            url="https://shopsacredground.com/book/janel/",
        )
        day = date(2026, 8, 4)

        today = captions.caption_today([a, b], "facebook", day)["text"]
        week_ahead = captions.caption_week_ahead([a, b], "facebook", day)["text"]
        week = captions.caption_week([a, b], "facebook", day)["text"]

        self.assertIn("Details & signup on each event page.", today)
        self.assertNotIn("ticket", today.lower())

        # Today keeps full date·time on each event (single-day post)
        self.assertIn("• Amber | Customized Therapeutic Massage Sessions\n", today)
        self.assertIn("  Tuesday, August 4 · 12:00 PM–5:00 PM\n", today)
        self.assertIn("  https://shopsacredground.com/book/amber/\n", today)
        self.assertIn(
            "https://shopsacredground.com/book/amber/\n\n• Divine Insight Sessions with Janel",
            today,
        )
        self.assertRegex(today, r"\n\n#SacredGround")
        self.assertNotIn("ticket", today.lower())

        # Week / week-ahead: day header + time-only lines (no repeated weekday on every row)
        for text in (week_ahead, week):
            self.assertIn("Tuesday, August 4\n\n• Amber | Customized Therapeutic Massage Sessions\n", text)
            self.assertIn("  12:00 PM–5:00 PM\n", text)
            self.assertIn("  https://shopsacredground.com/book/amber/\n", text)
            self.assertNotIn("Tuesday, August 4 · 12:00 PM–5:00 PM", text)
            self.assertIn(
                "https://shopsacredground.com/book/amber/\n\n• Divine Insight Sessions with Janel",
                text,
            )
            self.assertRegex(text, r"\n\n#SacredGround")
            self.assertNotIn("ticket", text.lower())

    def test_caption_week_ahead_day_sections_scannable(self) -> None:
        """Two-day night caption: clear day breaks, standalone goodnight, blank before tags."""
        from marketing import captions
        from marketing.models import Event
        from marketing.paths import voice

        wed_a = Event(
            id=1,
            title="Tina's Tarot & Rune Sessions",
            start_date="2026-08-05 12:00:00",
            end_date="2026-08-05 18:00:00",
            url="https://shopsacredground.com/tina/",
        )
        wed_b = Event(
            id=2,
            title="Soul Alignment w/ Karen",
            start_date="2026-08-05 19:00:00",
            end_date="2026-08-05 22:00:00",
            url="https://shopsacredground.com/karen/",
        )
        thu = Event(
            id=3,
            title="Tarot with Adie",
            start_date="2026-08-06 12:00:00",
            end_date="2026-08-06 17:00:00",
            url="https://shopsacredground.com/book/adie/",
        )
        day = date(2026, 8, 4)
        text = captions.caption_week_ahead([wed_a, wed_b, thu], "facebook", day)["text"]

        # Day section headers with blank line before first event of that day
        self.assertIn(
            "Wednesday, August 5\n\n• Tina's Tarot & Rune Sessions\n  12:00 PM–6:00 PM\n"
            "  https://shopsacredground.com/tina/",
            text,
        )
        self.assertIn(
            "https://shopsacredground.com/karen/\n\nThursday, August 6\n\n• Tarot with Adie\n"
            "  12:00 PM–5:00 PM\n  https://shopsacredground.com/book/adie/",
            text,
        )
        # Blank line between events on the same day
        self.assertIn(
            "https://shopsacredground.com/tina/\n\n• Soul Alignment w/ Karen",
            text,
        )
        # Goodnight closer stands alone (blank line before it; optional shop-pride
        # claim may sit between closer and hashtags).
        closers = list(voice().get("week_ahead_closers") or [])
        matched = [
            c
            for c in closers
            if f"\n\n{c}\n\n#" in text or f"\n\n{c}\n\n" in text
        ]
        self.assertTrue(matched, "expected a rotating goodnight closer before hashtags")
        self.assertRegex(text, r"\n\n#SacredGround")
        # Closer must appear before hashtags
        tag_at = text.find("\n#SacredGround")
        self.assertGreater(tag_at, 0)
        self.assertTrue(any(c in text[:tag_at] for c in matched))
        # Door/light must not appear inside an event block
        self.assertNotIn("Tina's Tarot & Rune Sessions\nThe door is always open", text)
        self.assertNotIn("Doors close at 7:05pm\nThe door is always open", text)

    def test_caption_community_meditation_special_block(self) -> None:
        """Daytime meditation block only; door/light is a week-ahead goodnight closer."""
        import hashlib

        from marketing import captions
        from marketing.meditation import meditation_event_block
        from marketing.models import Event
        from marketing.paths import voice

        janel = Event(
            id=2,
            title="Divine Insight Sessions with Janel: Akashic Records or Angel Card Readings",
            start_date="2026-08-04 13:00:00",
            end_date="2026-08-04 17:00:00",
            url="https://shopsacredground.com/book/janel/",
        )
        meditation = Event(
            id=99,
            title="Free Community Meditation",
            start_date="2026-08-04 19:00:00",
            end_date="2026-08-04 20:00:00",
            url="https://shopsacredground.com/event/free-community-meditation-2/",
        )
        day = date(2026, 8, 4)
        daytime_block = meditation_event_block(day=day, event=meditation)
        self.assertEqual(
            daytime_block,
            "• Free Community Meditation\n"
            "Tuesday night 7:00–8:00 PM\n"
            "All are welcome\n"
            "No sign-up needed\n"
            "Doors close at 7:05pm",
        )
        self.assertNotIn("With ", daytime_block)
        self.assertNotIn("Amber", daytime_block)
        self.assertIn("All are welcome", daytime_block)
        goodnight = "The door is always open...we will leave the light on"

        today = captions.caption_today([janel, meditation], "facebook", day)["text"]
        week_ahead = captions.caption_week_ahead(
            [janel, meditation], "facebook", day
        )["text"]
        week = captions.caption_week([janel, meditation], "facebook", day)["text"]
        solo = captions.caption_today([meditation], "instagram", day)["text"]

        for text in (today, week_ahead, week, solo):
            self.assertIn(daytime_block, text)
            self.assertIn("Doors close at 7:05pm", text)
            self.assertNotIn("8:05", text)
            self.assertNotIn("o'clock", text.lower())
            self.assertNotIn(
                "https://shopsacredground.com/event/free-community-meditation-2/",
                text,
            )
            # No generic Tuesday date/time line for meditation
            self.assertNotIn("Tuesday, August 4 · 7:00 PM", text)
            self.assertNotIn("7:00 PM–8:00 PM", text)
            # Goodnight must not be glued onto the daytime meditation block
            self.assertNotIn(daytime_block + "\n" + goodnight, text)

        # Daytime / non-night captions never use the evening goodnight closer
        for text in (today, solo, week):
            self.assertNotIn(goodnight, text)

        # Week-ahead rotates standalone goodnight closers; door/light is one of them
        closers = list(voice().get("week_ahead_closers") or [])
        self.assertIn(goodnight, closers)
        self.assertTrue(
            any(c in week_ahead for c in closers),
            "week_ahead should include a rotating goodnight closer",
        )
        # Prove the Founder goodnight line is selectable as a closer
        hit = None
        for i in range(500):
            seed = f"goodnight-probe|{i}"
            if int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(closers) == closers.index(
                goodnight
            ):
                hit = seed
                break
        self.assertIsNotNone(hit)
        self.assertEqual(captions._week_ahead_closer(hit), goodnight)

        # Blank line between Janel block and meditation block (anonymous — no host)
        self.assertIn(
            "https://shopsacredground.com/book/janel/\n\n• Free Community Meditation\n"
            "Tuesday night 7:00–8:00 PM\n",
            today,
        )
        self.assertIn("All are welcome", today)
        self.assertNotIn("With ", today)
        # Janel still gets normal when + URL
        self.assertIn("  Tuesday, August 4 · 1:00 PM–5:00 PM\n", today)
        self.assertIn("  https://shopsacredground.com/book/janel/\n", today)

        # Case-insensitive title match (stub / TEC variants)
        stub = Event(
            id=0,
            title="Tuesday Community Meditation at Sacred Ground",
            start_date="2026-08-04 19:00:00",
            end_date="2026-08-04 20:00:00",
            url="https://shopsacredground.com/event/meditation/",
        )
        stub_text = captions.caption_week([stub], "facebook", day)["text"]
        self.assertIn(daytime_block, stub_text)
        self.assertNotIn(goodnight, stub_text)
        self.assertNotIn("https://shopsacredground.com/event/meditation/", stub_text)

    def test_free_community_note_on_morning_multi_and_week_ahead(self) -> None:
        """Lions Gate / free community: explicit note on multi + week_ahead; soft CTA."""
        from marketing import captions
        from marketing.classify import is_free_community_event
        from marketing.models import Event

        melissa = Event(
            id=1,
            title="Shaman Medium Melissa",
            start_date="2026-08-08 11:00:00",
            end_date="2026-08-08 14:00:00",
            url="https://shopsacredground.com/book/melissa/",
            cost="$99",
        )
        lions = Event(
            id=25926,
            title="Lions Gate Meditation with Eve Free Community Event",
            start_date="2026-08-08 20:00:00",
            end_date="2026-08-08 21:00:00",
            url="https://shopsacredground.com/event/lions-gate-meditation-with-eve/",
            cost="Free",
        )
        # Title without "community" still qualifies via Free cost + lions gate cue
        lions_short = Event(
            id=25927,
            title="Lions Gate Meditation with Eve",
            start_date="2026-08-08 20:00:00",
            end_date="2026-08-08 21:00:00",
            url="https://shopsacredground.com/event/lions-gate-meditation-with-eve/",
            cost="Free",
        )
        self.assertTrue(is_free_community_event(lions))
        self.assertTrue(is_free_community_event(lions_short))

        note = "Free community gathering — all are welcome."
        day = date(2026, 8, 8)
        fri = date(2026, 8, 7)

        morning_multi = captions.caption_today([melissa, lions], "facebook", day)["text"]
        self.assertIn(note, morning_multi)
        self.assertIn("Lions Gate Meditation with Eve Free Community Event", morning_multi)

        # Friday morning: tomorrow=Sat lineup (multi) — note must appear
        fri_morning = captions.caption_today([melissa, lions], "facebook", day)["text"]
        self.assertIn(note, fri_morning)

        week_ahead = captions.caption_week_ahead(
            [melissa, lions], "facebook", fri
        )["text"]
        self.assertIn(note, week_ahead)
        self.assertIn(
            "Book a session when you’re ready — free community gatherings are open to all.",
            week_ahead,
        )
        self.assertNotIn("Call to book a session or grab your spot online.", week_ahead)

        # Paid-only week_ahead keeps the book CTA
        paid_only = captions.caption_week_ahead([melissa], "instagram", fri)["text"]
        self.assertIn("Call to book a session or grab your spot online.", paid_only)
        self.assertNotIn(note, paid_only)

        afternoon = captions.caption_afternoon_spotlight(lions, "facebook", fri)["text"]
        self.assertIn(note, afternoon)

        # Sat morning today+tomorrow merge still carries the note (no duplicate spam)
        sat_morning = captions.caption_today(
            [melissa],
            "facebook",
            day,
            today_events=[lions],
        )["text"]
        self.assertEqual(sat_morning.count(note), 1)

        # Same-day flyer + today merge: lead with today, not “tonight” / “tomorrow”
        sunday = Event(
            id=25384,
            title="Divine Insight Sessions with Janel: Akashic Records or Angel Card Readings",
            start_date="2026-08-09 12:00:00",
            end_date="2026-08-09 17:00:00",
            url="https://shopsacredground.com/book/janel/",
        )
        mixed = captions.caption_today(
            [sunday],
            "facebook",
            date(2026, 8, 9),
            today_events=[lions],
            flyer_day=date(2026, 8, 8),
            publish_day=date(2026, 8, 8),
        )
        hook_l = mixed["hook"].lower()
        self.assertTrue(
            "today" in hook_l,
            f"mixed same-day flyer should lead with today, got: {mixed['hook']}",
        )
        self.assertNotIn("tonight", hook_l)
        # Today events listed before tomorrow section
        self.assertLess(
            mixed["text"].find("Lions Gate"),
            mixed["text"].find("Divine Insight"),
        )
        self.assertIn("Today at Sacred Ground", mixed["text"])
        self.assertIn("Tomorrow at Sacred Ground", mixed["text"])

        tomorrow_only = captions.caption_today(
            [sunday], "facebook", date(2026, 8, 9)
        )
        self.assertIn("tomorrow", tomorrow_only["hook"].lower())
        self.assertNotIn("tonight", tomorrow_only["hook"].lower())

        today_only = captions.caption_today(
            [],
            "facebook",
            date(2026, 8, 9),
            today_events=[lions],
            flyer_day=date(2026, 8, 8),
            publish_day=date(2026, 8, 8),
        )
        self.assertIn("today", today_only["hook"].lower())
        self.assertNotIn("tonight", today_only["hook"].lower())
        self.assertNotIn("tomorrow", today_only["hook"].lower())

        from marketing import schedule

        self.assertEqual(
            schedule.morning_campaign_word(
                flyer_day=date(2026, 8, 8),
                publish_day=date(2026, 8, 8),
                prebranded=True,
            ),
            "",
        )
        self.assertEqual(
            schedule.morning_campaign_word(
                flyer_day=date(2026, 8, 8),
                publish_day=date(2026, 8, 8),
                prebranded=False,
            ),
            "TODAY",
        )
        self.assertEqual(
            schedule.morning_campaign_word(
                flyer_day=date(2026, 8, 9),
                publish_day=date(2026, 8, 8),
                prebranded=False,
            ),
            "TOMORROW",
        )

        # Tuesday Free Community Meditation still uses meditation block (doors close)
        tue_med = Event(
            id=99,
            title="Free Community Meditation",
            start_date="2026-08-04 19:00:00",
            end_date="2026-08-04 20:00:00",
            url="https://shopsacredground.com/event/free-community-meditation-2/",
            cost="Free",
        )
        self.assertTrue(is_free_community_event(tue_med))
        med_today = captions.caption_today([tue_med], "facebook", date(2026, 8, 4))["text"]
        self.assertIn("Doors close at 7:05pm", med_today)
        self.assertIn("All are welcome", med_today)

    def test_tuesday_meditation_schedule_and_holiday_skips(self) -> None:
        from marketing import schedule

        tue = date(2026, 8, 4)  # Tuesday, not a holiday
        self.assertTrue(schedule.should_run_tuesday_meditation(tue))
        self.assertFalse(schedule.is_tuesday_meditation_holiday(tue))
        plan = schedule.schedule_tuesday_meditation(tue)
        self.assertTrue(plan.recommended_at.startswith("2026-08-04T16:00:00"))

        wed = date(2026, 8, 5)
        self.assertFalse(schedule.should_run_tuesday_meditation(wed))

        # Holiday Tuesdays must skip (Chicago local month/day)
        xmas_eve_tue = date(2024, 12, 24)
        xmas_day_tue = date(2029, 12, 25)
        nye_tue = date(2024, 12, 31)
        nyd_tue = date(2030, 1, 1)
        for d, name in (
            (xmas_eve_tue, "christmas_eve"),
            (xmas_day_tue, "christmas_day"),
            (nye_tue, "new_years_eve"),
            (nyd_tue, "new_years_day"),
        ):
            self.assertEqual(d.weekday(), 1, msg=f"{d} should be Tuesday")
            self.assertTrue(schedule.is_tuesday_meditation_holiday(d))
            self.assertEqual(schedule.tuesday_meditation_holiday_name(d), name)
            self.assertFalse(schedule.should_run_tuesday_meditation(d))

    def test_tuesday_meditation_caption_daytime_block_no_goodnight(self) -> None:
        from marketing import captions
        from marketing.meditation import host_for_day, meditation_event_block

        day = date(2026, 8, 4)
        daytime_block = meditation_event_block(day=day)
        host = host_for_day(day)
        self.assertIsNotNone(host)
        goodnight = "The door is always open...we will leave the light on"

        for platform in ("facebook", "instagram"):
            text = captions.caption_tuesday_meditation(platform, day)["text"]
            self.assertIn(daytime_block, text)
            self.assertIn("Doors close at 7:05pm", text)
            self.assertIn("Tuesday night 7:00–8:00 PM", text)
            self.assertNotIn("8:05", text)
            self.assertNotIn("With ", text)
            self.assertNotIn(host.practitioner, text)
            self.assertNotIn(host.style, text)
            self.assertIn("#SacredGround", text)
            self.assertNotIn(goodnight, text)
            self.assertNotIn("o'clock", text.lower())
            self.assertNotIn("leave the light", text.lower())
            self.assertNotIn(
                "https://shopsacredground.com/event/free-community-meditation",
                text,
            )

    def test_tuesday_meditation_pipeline_publishes_tuesdays_skips_holidays(self) -> None:
        from marketing import images, pipeline, store
        from marketing.paths import settings

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        pool = list(
            (settings().get("campaigns") or {})
            .get("tuesday_meditation", {})
            .get("image_urls")
            or []
        )
        self.assertGreaterEqual(len(pool), 3)

        # Ordinary Tuesday → FB + IG drafts at 4pm
        as_of = datetime(2026, 8, 4, 10, 0, tzinfo=ZoneInfo("America/Chicago"))
        result = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertTrue(result["ok"])
        tm = [d for d in result["drafts"] if d["campaign"] == "tuesday_meditation"]
        expected = _campaign_platforms("tuesday_meditation")
        self.assertEqual(len(tm), len(expected))
        platforms = {d["platform"] for d in tm}
        self.assertEqual(platforms, expected)

        drafts = store.list_drafts()
        tm_fb = next(
            d
            for d in drafts
            if d["campaign"] == "tuesday_meditation" and d["platform"] == "facebook"
        )
        sched = tm_fb["schedule_recommendation"]["recommended_at"]
        self.assertTrue(sched.startswith("2026-08-04T16:00:00"))
        cap = tm_fb["caption"]["text"]
        self.assertIn("• Free Community Meditation\nTuesday night 7:00–8:00 PM\n", cap)
        self.assertIn("All are welcome", cap)
        self.assertIn("Doors close at 7:05pm", cap)
        self.assertNotIn("With ", cap)
        self.assertNotIn("The door is always open", cap)
        self.assertNotIn("o'clock", cap.lower())
        self.assertIn(tm_fb["image"]["url"], pool)
        self.assertEqual(tm_fb["image"]["rule"], "tuesday_meditation_pool")

        # Holiday Tuesday → skip, no drafts
        as_of_xmas = datetime(2024, 12, 24, 10, 0, tzinfo=ZoneInfo("America/Chicago"))
        result_x = pipeline.generate_batch(source="fixture", as_of=as_of_xmas)
        self.assertTrue(result_x["ok"])
        tm_x = [
            d for d in result_x["drafts"] if d["campaign"] == "tuesday_meditation"
        ]
        self.assertEqual(tm_x, [])
        skip_reasons = {
            s.get("reason")
            for s in result_x.get("draft_skips") or []
            if s.get("campaign") == "tuesday_meditation"
        }
        self.assertIn("holiday_skip", skip_reasons)

        # Non-Tuesday → not_tuesday skip
        as_of_wed = datetime(2026, 8, 5, 10, 0, tzinfo=ZoneInfo("America/Chicago"))
        result_w = pipeline.generate_batch(source="fixture", as_of=as_of_wed)
        skip_w = {
            s.get("reason")
            for s in result_w.get("draft_skips") or []
            if s.get("campaign") == "tuesday_meditation"
        }
        self.assertIn("not_tuesday", skip_w)

    def test_meditation_host_iso_week_rotation_and_shared_block(self) -> None:
        """Roster still rotates for ops; public captions stay anonymous + shared."""
        from marketing import captions
        from marketing.meditation import (
            MeditationHost,
            host_for_day,
            iso_week_rotation_index,
            load_host_roster,
            meditation_event_block,
            parse_host_from_event,
        )
        from marketing.models import Event

        roster = load_host_roster()
        self.assertGreaterEqual(len(roster), 4)

        tue_a = date(2026, 8, 11)  # next Tuesday after Aug 4
        tue_b = date(2026, 8, 18)
        self.assertEqual(tue_a.weekday(), 1)
        self.assertEqual(tue_b.weekday(), 1)
        self.assertNotEqual(
            iso_week_rotation_index(tue_a, len(roster)),
            iso_week_rotation_index(tue_b, len(roster)),
        )
        host_a = host_for_day(tue_a)
        host_b = host_for_day(tue_b)
        self.assertIsNotNone(host_a)
        self.assertIsNotNone(host_b)
        self.assertNotEqual(host_a, host_b)

        anonymous = (
            "• Free Community Meditation\n"
            "Tuesday night 7:00–8:00 PM\n"
            "All are welcome\n"
            "No sign-up needed\n"
            "Doors close at 7:05pm"
        )
        block_a = meditation_event_block(day=tue_a)
        block_b = meditation_event_block(day=tue_b)
        self.assertEqual(block_a, anonymous)
        self.assertEqual(block_b, anonymous)
        self.assertNotIn(host_a.practitioner, block_a)
        self.assertNotIn(host_b.practitioner, block_b)

        # Shared helper: Today meditation block == tuesday_meditation block for same day
        med = Event(
            id=99,
            title="Free Community Meditation",
            start_date=f"{tue_a.isoformat()} 19:00:00",
            end_date=f"{tue_a.isoformat()} 20:00:00",
            url="https://shopsacredground.com/event/free-community-meditation-2/",
        )
        today_text = captions.caption_today([med], "facebook", tue_a)["text"]
        solo_text = captions.caption_tuesday_meditation("facebook", tue_a)["text"]
        self.assertIn(block_a, today_text)
        self.assertIn(block_a, solo_text)

        # TEC-embedded host parses for ops, but public block stays anonymous
        tec = Event(
            id=1,
            title="Free Community Meditation with Amber",
            start_date=f"{tue_a.isoformat()} 19:00:00",
            end_date=f"{tue_a.isoformat()} 20:00:00",
            url="https://shopsacredground.com/event/free-community-meditation/",
            description="With Pat Sample · Crystal bowl stillness. All are welcome.",
        )
        parsed = parse_host_from_event(tec)
        # Description "With Pat Sample · …" wins; title "with Amber" has no style.
        self.assertEqual(
            parsed,
            MeditationHost(practitioner="Pat Sample", style="Crystal bowl stillness"),
        )
        tec_block = meditation_event_block(day=tue_a, event=tec)
        self.assertEqual(tec_block, anonymous)
        self.assertNotIn("Amber", tec_block)
        self.assertNotIn("Pat Sample", tec_block)

        bare = meditation_event_block(day=tue_a, roster=[])
        self.assertEqual(bare, anonymous)

        # week_ahead listing must stay anonymous even when roster names Amber that week
        week_text = captions.caption_week_ahead([tec], "facebook", tue_a)["text"]
        self.assertIn(anonymous, week_text)
        self.assertNotIn("Amber", week_text)
        self.assertNotIn("With ", week_text)

        # TEC themed title + series slug still counts as community meditation
        from marketing import classify

        themed = Event(
            id=23812,
            title="Meditation with Lisa Maria – Free Community Event",
            start_date="2026-10-06 19:00:00",
            end_date="2026-10-06 20:00:00",
            url="https://shopsacredground.com/event/meditation-free-community-event-8/",
            description="Step away from the noise and into shared stillness.",
            cost="Free",
        )
        self.assertTrue(classify.is_community_meditation(themed))
        afternoon_med = captions.caption_afternoon_spotlight(
            themed, "facebook", date(2026, 10, 5)
        )["text"]
        self.assertIn("Free Community Meditation", afternoon_med)
        self.assertIn("Doors close at 7:05pm", afternoon_med)
        self.assertIn("All are welcome", afternoon_med)
        self.assertIn("No sign-up needed", afternoon_med)
        self.assertNotIn("Lisa Maria", afternoon_med)
        self.assertNotIn("Lisa", afternoon_med)
        lions_named = Event(
            id=25926,
            title="Lions Gate Meditation with Eve Free Community Event",
            start_date="2026-08-08 20:00:00",
            end_date="2026-08-08 21:00:00",
            url="https://shopsacredground.com/event/lions-gate-meditation-with-eve/",
            cost="Free",
        )
        self.assertFalse(classify.is_community_meditation(lions_named))

    def test_morning_lineup_is_full_today_plus_tomorrow(self) -> None:
        """Sun 9am: Janel + Randa/Richard + Quantum, then Monday — today-first."""
        from marketing import captions, classify
        from marketing.models import Event
        from marketing.paths import settings

        today_cfg = (settings().get("campaigns") or {}).get("today") or {}
        self.assertTrue(bool(today_cfg.get("include_publish_day", True)))
        self.assertFalse(bool(today_cfg.get("include_same_day_evening")))
        self.assertEqual(str(today_cfg.get("schedule_local_time") or ""), "09:00")

        sun = date(2026, 8, 9)
        as_of = datetime(2026, 8, 9, 9, 0, tzinfo=ZoneInfo("America/Chicago"))
        events = [
            Event(
                id=25384,
                title="Divine Insight Sessions with Janel",
                start_date="2026-08-09 12:00:00",
                end_date="2026-08-09 17:00:00",
                url="https://shopsacredground.com/book/janel/",
            ),
            Event(
                id=24616,
                title="Restore Your Solar Plexus with Randa Clark & Richard Popp",
                start_date="2026-08-09 13:00:00",
                end_date="2026-08-09 17:00:00",
                url="https://shopsacredground.com/book/richard/",
            ),
            Event(
                id=24273,
                title="Quantum Chakras Event",
                start_date="2026-08-09 18:00:00",
                end_date="2026-08-09 20:00:00",
                url="https://shopsacredground.com/eve-chakra/",
            ),
            Event(
                id=23851,
                title="Lisa Maria Intuitive Tarot",
                start_date="2026-08-10 12:00:00",
                end_date="2026-08-10 17:00:00",
                url="https://shopsacredground.com/book/lisa-maria/",
            ),
        ]
        combined, tomorrow, today_ev, target = classify.morning_lineup_events(
            events, sun, after=as_of
        )
        self.assertEqual(target, date(2026, 8, 10))
        self.assertEqual([e.id for e in today_ev], [25384, 24616, 24273])
        self.assertEqual([e.id for e in tomorrow], [23851])
        self.assertEqual([e.id for e in combined], [25384, 24616, 24273, 23851])

        cap = captions.caption_today(
            tomorrow,
            "facebook",
            target,
            today_events=today_ev,
            flyer_day=sun,
            publish_day=sun,
        )
        hook = cap["hook"].lower()
        self.assertIn("today", hook)
        self.assertNotIn("tonight", hook)
        text = cap["text"]
        self.assertIn("Janel", text)
        self.assertIn("Randa", text)
        self.assertIn("Quantum Chakras", text)
        self.assertIn("Lisa Maria", text)
        self.assertIn("Today at Sacred Ground", text)
        self.assertIn("Tomorrow at Sacred Ground", text)
        self.assertLess(text.find("Janel"), text.find("Lisa Maria"))

    def test_week_ahead_horizon_is_two_days(self) -> None:
        from marketing import classify
        from marketing.models import Event
        from marketing.paths import settings

        wa = (settings().get("campaigns") or {}).get("week_ahead") or {}
        self.assertEqual(int(wa.get("horizon_days") or 0), 2)
        self.assertEqual(int(wa.get("horizon_start_offset_days") or 0), 1)
        self.assertFalse(bool(wa.get("include_same_day_evening")))
        self.assertIn("2", str(wa.get("label") or ""))

        events = [
            Event(
                id=i,
                title=f"Event {d.isoformat()}",
                start_date=f"{d.isoformat()} 12:00:00",
                end_date=f"{d.isoformat()} 17:00:00",
                url=f"https://shopsacredground.com/e/{i}/",
            )
            for i, d in enumerate(
                [
                    date(2026, 8, 6),
                    date(2026, 8, 7),
                    date(2026, 8, 8),
                    date(2026, 8, 9),
                ],
                start=1,
            )
        ]
        window_start = date(2026, 8, 6)
        ahead = classify.events_next_days(events, window_start, days=2)
        days = classify.event_calendar_days(ahead)
        self.assertEqual(days, [date(2026, 8, 6), date(2026, 8, 7)])
        # Clamp never widens even if extra days sneak in
        wide = events + [
            Event(
                id=99,
                title="Too far",
                start_date="2026-08-08 12:00:00",
                end_date="2026-08-08 13:00:00",
                url="https://shopsacredground.com/e/99/",
            )
        ]
        clamped = classify.clamp_events_to_horizon(wide, window_start, 2)
        self.assertEqual(
            classify.event_calendar_days(clamped),
            [date(2026, 8, 6), date(2026, 8, 7)],
        )

    def test_week_ahead_sat_7pm_is_sun_mon_only(self) -> None:
        """Sat 7pm week_ahead → Sunday + Monday only (no Saturday slate)."""
        from marketing import captions, classify
        from marketing.models import Event

        sat = date(2026, 8, 8)
        sun = date(2026, 8, 9)
        mon = date(2026, 8, 10)
        tue = date(2026, 8, 11)
        as_of = datetime(2026, 8, 8, 19, 0, tzinfo=ZoneInfo("America/Chicago"))

        events = [
            Event(
                id=1,
                title="Saturday Morning Session",
                start_date="2026-08-08 10:00:00",
                end_date="2026-08-08 12:00:00",
                url="https://shopsacredground.com/e/1/",
            ),
            Event(
                id=2,
                title="Tarot With Andre",
                start_date="2026-08-08 18:00:00",
                end_date="2026-08-08 21:00:00",
                url="https://shopsacredground.com/e/2/",
            ),
            Event(
                id=3,
                title="Lions Gate Meditation Free Community",
                start_date="2026-08-08 20:00:00",
                end_date="2026-08-08 21:30:00",
                cost="Free",
                url="https://shopsacredground.com/e/3/",
            ),
            Event(
                id=4,
                title="Sunday Janel",
                start_date="2026-08-09 12:00:00",
                end_date="2026-08-09 17:00:00",
                url="https://shopsacredground.com/e/4/",
            ),
            Event(
                id=5,
                title="Monday Lisa Maria",
                start_date="2026-08-10 12:00:00",
                end_date="2026-08-10 17:00:00",
                url="https://shopsacredground.com/e/5/",
            ),
            Event(
                id=6,
                title="Tuesday Too Far",
                start_date="2026-08-11 12:00:00",
                end_date="2026-08-11 17:00:00",
                url="https://shopsacredground.com/e/6/",
            ),
        ]

        ahead, window_start, horizon = classify.week_ahead_lineup_events(
            events, sat, after=as_of
        )
        self.assertEqual(horizon, 2)
        self.assertEqual(window_start, sun)
        self.assertEqual(classify.event_calendar_days(ahead), [sun, mon])
        titles = {e.title for e in ahead}
        self.assertIn("Sunday Janel", titles)
        self.assertIn("Monday Lisa Maria", titles)
        self.assertNotIn("Saturday Morning Session", titles)
        self.assertNotIn("Tarot With Andre", titles)
        self.assertNotIn("Lions Gate Meditation Free Community", titles)
        self.assertNotIn("Tuesday Too Far", titles)

        # Same-day evening helper must not reintroduce Saturday when flag is off
        merged = classify.with_same_day_evening(
            ahead, events, sat, after=as_of, campaign_key="week_ahead"
        )
        self.assertEqual(classify.event_calendar_days(merged), [sun, mon])

        text = captions.caption_week_ahead(ahead, "facebook", sat)["text"]
        self.assertIn("Sunday, August 9", text)
        self.assertIn("Monday, August 10", text)
        self.assertNotIn("Saturday, August 8", text)
        self.assertNotIn("Tuesday, August 11", text)

        # Sunday 7pm → Mon + Tue
        sun_as_of = datetime(2026, 8, 9, 19, 0, tzinfo=ZoneInfo("America/Chicago"))
        ahead_sun, start_sun, _ = classify.week_ahead_lineup_events(
            events, sun, after=sun_as_of
        )
        self.assertEqual(start_sun, mon)
        self.assertEqual(classify.event_calendar_days(ahead_sun), [mon, tue])
        sun_text = captions.caption_week_ahead(ahead_sun, "instagram", sun)["text"]
        self.assertIn("Monday, August 10", sun_text)
        self.assertIn("Tuesday, August 11", sun_text)
        self.assertNotIn("Sunday, August 9", sun_text)
        self.assertNotIn("Saturday, August 8", sun_text)

    def test_night_creatives_rotate_not_storefront_only(self) -> None:
        from marketing.atmosphere import _eligible_creative_pool, atmosphere_config, nighttime_plan

        atmosphere_config.cache_clear()
        creatives = 0
        storefronts = 0
        ids = []
        for i in range(20):
            d = date(2026, 8, 1) + timedelta(days=i)
            plan = nighttime_plan(d)
            if plan.get("mode") in ("full_moon", "holiday", "celestial"):
                continue
            cid = str(plan.get("creative_id") or "")
            url = str(plan.get("image_url") or "")
            ids.append(cid)
            self.assertNotIn("Screenshot-2026-03-05", url)
            self.assertNotIn("logo-sun-sky", url)
            self.assertNotIn("sun-in-moon", url)
            self.assertNotIn("logo-sun-horizon", url)
            storefront_ids = {str(p.get("id") or "") for p in _eligible_creative_pool(d)[1]}
            if cid in storefront_ids:
                storefronts += 1
            else:
                creatives += 1
                self.assertTrue(
                    "creative" in url
                    or "ai_generated" in url
                    or cid.endswith(("_night_watch", "_night_journey", "_night_om", "_night_silhouette"))
                    or bool(cid),
                    f"expected creative plate, got {cid} {url}",
                )
        self.assertGreaterEqual(len(ids), 15)
        self.assertGreaterEqual(creatives, len(ids) - 5)
        self.assertLessEqual(storefronts, 5)
        # Not stuck on one plate
        self.assertGreaterEqual(len(set(ids)), 8)

    def test_fair_flag_night_date_plates_unlock_from_sep_28(self) -> None:
        """Founder Sep 28: reviewed fair-flag nights go out. Oct 9 and 10 became 10/10 Portal."""
        from marketing.atmosphere import atmosphere_config, nighttime_plan

        atmosphere_config.cache_clear()
        tonight = nighttime_plan(date(2026, 9, 28))
        self.assertIn("sg-night-fair-flag-2026-09-28", str(tonight.get("image_url") or ""))
        self.assertTrue(tonight.get("prebranded"))

        libra = nighttime_plan(date(2026, 10, 9))
        self.assertIn("sg-night-2026-10-09-get-ready-1010", str(libra.get("image_url") or ""))

        sep27 = nighttime_plan(date(2026, 9, 27))
        self.assertNotIn("sg-night-fair-flag-", str(sep27.get("image_url") or ""))

        oct10 = nighttime_plan(date(2026, 10, 10))
        self.assertNotIn("sg-night-fair-flag-", str(oct10.get("image_url") or ""))
        self.assertIn("sg-night-2026-10-10-1010-portal", str(oct10.get("image_url") or ""))

    def test_hanukkah_night_date_plates_dec4_11(self) -> None:
        """Founder Dec 1: unique Hanukkah 7pm every night. Dec 8 and 11 are combo plates."""
        from marketing.atmosphere import atmosphere_config, nighttime_plan
        from marketing.images import plan_image, skip_brand_overlays

        atmosphere_config.cache_clear()
        expected = {
            date(2026, 12, 4): "sg-night-2026-12-04-hanukkah-first-night.jpg",
            date(2026, 12, 5): "sg-night-2026-12-05-hanukkah-second-night.jpg",
            date(2026, 12, 7): "sg-night-2026-12-07-hanukkah-fourth-night.jpg",
            date(2026, 12, 8): "sg-night-2026-12-08-fifth-night-sag.jpg",
            date(2026, 12, 9): "sg-night-2026-12-09-hanukkah-sixth-night.jpg",
            date(2026, 12, 10): "sg-night-2026-12-10-hanukkah-seventh-night.jpg",
            date(2026, 12, 11): "sg-night-2026-12-11-eighth-night-portal.jpg",
        }
        urls = []
        for day, slug in expected.items():
            plan = nighttime_plan(day)
            url = str(plan.get("image_url") or "")
            self.assertIn(slug, url, day)
            self.assertTrue(plan.get("prebranded"), day)
            self.assertEqual(plan.get("holiday"), "hanukkah", day)
            img = plan_image([], "week_ahead", day=day)
            self.assertEqual(img.url, url)
            self.assertTrue(skip_brand_overlays(img), day)
            urls.append(url)
        self.assertEqual(len(urls), len(set(urls)))

        sag = nighttime_plan(date(2026, 12, 8))
        self.assertEqual(sag.get("celestial"), "new_moon_sagittarius_2026")
        portal = nighttime_plan(date(2026, 12, 11))
        self.assertEqual(portal.get("celestial"), "portal_1212_2026")

        plates = (atmosphere_config().get("nighttime") or {}).get("date_plates") or {}
        self.assertEqual(plates["2026-12-08"].get("media_id"), 36267)
        self.assertEqual(plates["2026-12-11"].get("media_id"), 36268)
        self.assertEqual(plates["2026-12-08"].get("held_spare_media_id"), 36174)
        self.assertEqual(plates["2026-12-11"].get("held_spare_media_id"), 36171)

        # Dec 6 was retired as the wrong Hanukkah night: hold, never substitute.
        from marketing import captions
        from marketing.models import Event

        retired = date(2026, 12, 6)
        self.assertTrue(plates["2026-12-06"].get("retired"))
        self.assertEqual(nighttime_plan(retired).get("held_reason"), "retired_date_plate")
        held = plan_image([], "week_ahead", day=retired)
        self.assertIsNone(held.url)
        self.assertEqual(held.rule, "retired_date_plate")
        ev = Event(
            id=1,
            title="Sample Session",
            start_date="2026-12-07 12:00:00",
            end_date="2026-12-07 13:00:00",
            url="https://shopsacredground.com/event/sample/",
        )
        cap = captions.caption_week_ahead([ev], "facebook", retired)
        self.assertNotIn("DO NOT USE", cap["text"])

    def test_christmas_night_date_plates_dec13_26(self) -> None:
        """Founder Dec 1: unique Christmas 7pm. Solstice 20 and Cancer 23 stay celestial."""
        from marketing.atmosphere import atmosphere_config, nighttime_plan
        from marketing.images import plan_image, skip_brand_overlays

        atmosphere_config.cache_clear()
        expected = {
            date(2026, 12, 13): "sg-night-2026-12-13-christmas-tree.jpg",
            date(2026, 12, 14): "sg-night-2026-12-14-christmas-wreath.jpg",
            date(2026, 12, 15): "sg-night-2026-12-15-christmas-for-you.jpg",
            date(2026, 12, 16): "sg-night-2026-12-16-christmas-bow.jpg",
            date(2026, 12, 17): "sg-night-2026-12-17-christmas-pair.jpg",
            date(2026, 12, 18): "sg-night-2026-12-18-christmas-ornament.jpg",
            date(2026, 12, 19): "sg-night-2026-12-19-christmas-cane.jpg",
            date(2026, 12, 21): "sg-night-2026-12-21-christmas-sleigh.jpg",
            date(2026, 12, 22): "sg-night-2026-12-22-christmas-guard.jpg",
            date(2026, 12, 24): "sg-night-2026-12-24-christmas-star.jpg",
            date(2026, 12, 25): "sg-night-2026-12-25-christmas-path.jpg",
            date(2026, 12, 26): "sg-night-2026-12-26-christmas-bells.jpg",
        }
        urls = []
        for day, slug in expected.items():
            plan = nighttime_plan(day)
            url = str(plan.get("image_url") or "")
            self.assertIn(slug, url, day)
            self.assertTrue(plan.get("prebranded"), day)
            self.assertEqual(plan.get("holiday"), "christmas", day)
            self.assertNotIn("sg-night-christmas.png", url)
            self.assertNotIn("christmas-forest-tree", url)
            self.assertNotIn("sg-night-full-moon", url)
            img = plan_image([], "week_ahead", day=day)
            self.assertEqual(img.url, url)
            self.assertTrue(skip_brand_overlays(img), day)
            urls.append(url)
        self.assertEqual(len(urls), len(set(urls)))

        solstice = nighttime_plan(date(2026, 12, 20))
        self.assertIn("sg-night-2026-12-20-solstice.jpg", str(solstice.get("image_url") or ""))
        self.assertEqual(solstice.get("celestial"), "winter_solstice_2026")
        cancer = nighttime_plan(date(2026, 12, 23))
        self.assertIn("sg-night-2026-12-23-fullmoon.jpg", str(cancer.get("image_url") or ""))
        self.assertEqual(cancer.get("celestial"), "full_moon_cancer_supermoon_2026")

        plates = (atmosphere_config().get("nighttime") or {}).get("date_plates") or {}
        self.assertEqual(plates["2026-12-13"].get("media_id"), 36281)
        self.assertEqual(plates["2026-12-26"].get("media_id"), 36290)
        self.assertEqual(plates["2026-12-20"].get("media_id"), 36172)
        self.assertEqual(plates["2026-12-23"].get("media_id"), 36175)

    def test_night_pool_excludes_daytime_sun_and_repeats(self) -> None:
        """Founder 2026-08-09: no sun-in-sky plates; no same URL two nights in a row."""
        import json

        from marketing import images
        from marketing.atmosphere import (
            _eligible_creative_pool,
            atmosphere_config,
            nighttime_plan,
        )

        atmosphere_config.cache_clear()
        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        os.makedirs(os.path.dirname(images.IMAGE_USAGE_PATH), exist_ok=True)

        creatives, _storefronts = _eligible_creative_pool(date(2026, 8, 9))
        ids = {str(p.get("id") or "") for p in creatives}
        urls = {str(p.get("url") or "") for p in creatives}
        self.assertNotIn("logo_sun_sky", ids)
        self.assertNotIn("sun_in_moon", ids)
        self.assertNotIn("logo_sun_horizon", ids)
        for u in urls:
            self.assertNotIn("logo-sun-sky", u)
            self.assertNotIn("sun-in-moon", u)
            self.assertNotIn("logo-sun-horizon", u)

        # Retired daytime-sun URLs must never be selected even across many days.
        banned = {
            "https://shopsacredground.com/wp-content/uploads/sg-night-creative-logo-sun-sky-v2.png",
            "https://shopsacredground.com/wp-content/uploads/sg-night-creative-sun-in-moon-v2.png",
            "https://shopsacredground.com/wp-content/uploads/sg-night-creative-logo-sun-horizon.png",
        }
        for i in range(40):
            d = date(2026, 8, 1) + timedelta(days=i)
            for platform in ("facebook", "instagram"):
                plan = nighttime_plan(d, platform=platform)
                if plan.get("mode") in ("full_moon", "holiday", "celestial"):
                    continue
                self.assertNotIn(str(plan.get("image_url") or ""), banned)

        # Yesterday's IG URL must not be reused tonight (either platform).
        sun = date(2026, 8, 9)
        y_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "sg-night-creative-neon-fog-alley.png"
        )
        with open(images.IMAGE_USAGE_PATH, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "history": [
                        {
                            "date": "2026-08-08",
                            "url": y_url,
                            "rule": "week_ahead_creative_neon_fog_alley",
                            "campaign": "week_ahead",
                            "platform": "instagram",
                        }
                    ]
                },
                fh,
            )
        for platform in ("facebook", "instagram"):
            plan = nighttime_plan(sun, platform=platform)
            self.assertNotEqual(str(plan.get("image_url") or ""), y_url)

    def test_night_pool_excludes_snow_outside_winter(self) -> None:
        """Founder Sep 5 2026: snow mountains / winter village not in Sep (fall)."""
        from marketing.atmosphere import _eligible_creative_pool, atmosphere_config

        atmosphere_config.cache_clear()
        snowy = {
            "aurora_winter_village",
            "crystal_mountain_v2",
            "moonlit_lake_v2",
            "season_winter_storefront",
        }
        for day in (date(2026, 9, 5), date(2026, 6, 15), date(2026, 4, 10)):
            creatives, storefronts = _eligible_creative_pool(day)
            ids = {str(p.get("id") or "") for p in creatives + storefronts}
            self.assertFalse(ids & snowy, f"snow leaked on {day}: {ids & snowy}")
        creatives_w, storefronts_w = _eligible_creative_pool(date(2026, 12, 20))
        ids_w = {str(p.get("id") or "") for p in creatives_w + storefronts_w}
        self.assertTrue(snowy <= ids_w)

    def test_fb_ig_shared_images_single_image_mode(self) -> None:
        """Single-image mode: FB+IG share one media URL (pipeline plans once)."""
        from marketing import images, pipeline, store
        from marketing.atmosphere import atmosphere_config, nighttime_plan
        from marketing.models import Event

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()
        images.morning_flyers.cache_clear()
        atmosphere_config.cache_clear()

        self._drop_flyers("2026-09-02", "2026-09-07", "2026-08-03")
        day = date(2026, 9, 2)  # Wednesday — no date flyer; multi-event rotation pool
        generic_multi = [
            Event(
                id=401,
                title="Crystal Browse Hour",
                start_date="2026-09-02 12:00:00",
                end_date="2026-09-02 14:00:00",
                url="https://shopsacredground.com/event/a/",
            ),
            Event(
                id=402,
                title="Tea & Chat",
                start_date="2026-09-02 15:00:00",
                end_date="2026-09-02 16:00:00",
                url="https://shopsacredground.com/event/b/",
            ),
        ]
        # Pipeline-style: plan once (facebook salt), reuse for both platforms.
        shared = images.plan_image(
            generic_multi, "today", day=day, platform="facebook"
        )
        self.assertEqual(shared.rule, "multi_event_rotation")
        self.assertTrue(shared.url)
        self.assertEqual(
            images.plan_image(
                generic_multi, "today", day=day, platform="facebook"
            ).url,
            shared.url,
        )

        # Date-keyed morning flyers: single-image mode — plan once, same URL on FB+IG.
        # Do not pass the shared URL as exclude_urls (that is cross-slot never-reuse,
        # not same-slot FB+IG pairing).
        flyer_day = date(2026, 8, 6)
        f_fb = images.plan_image([], "today", day=flyer_day, platform="facebook")
        f_ig = images.plan_image([], "today", day=flyer_day, platform="instagram")
        self.assertEqual(f_fb.rule, "morning_flyer")
        self.assertEqual(f_ig.rule, "morning_flyer")
        self.assertTrue(f_fb.prebranded and f_ig.prebranded)
        # Primary only — never the eve-quantum priced alt.
        self.assertNotIn("eve-quantum", f_fb.url or "")
        self.assertIn("sg-morning-flyer-2026-08-06-today-collage", f_fb.url or "")
        self.assertEqual(f_fb.url, f_ig.url)
        from marketing import morning_flyers as mf

        # Default: ignore url_instagram; share primary url.
        dual = {
            "label": "Dual test",
            "covers": ["Tai Chi Gung with Sherry Gurley", "Tarot with Adie"],
            "url": "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-dual-a.png",
            "url_instagram": "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-dual-b.png",
            "prebranded": True,
        }
        fb_u, shared_fb = mf.select_flyer_url_for_platform(dual, "facebook")
        ig_u, shared_ig = mf.select_flyer_url_for_platform(dual, "instagram")
        self.assertTrue(shared_fb and shared_ig)
        self.assertEqual(fb_u, ig_u)
        self.assertEqual(fb_u, dual["url"])
        # Opt-in only: allow_ig_variant restores distinct IG URL.
        dual_opt = dict(dual)
        dual_opt["allow_ig_variant"] = True
        fb2, _ = mf.select_flyer_url_for_platform(dual_opt, "facebook")
        ig2, shared2 = mf.select_flyer_url_for_platform(dual_opt, "instagram")
        self.assertEqual(fb2, dual["url"])
        self.assertEqual(ig2, dual["url_instagram"])
        self.assertFalse(shared2)
        self.assertNotIn("$", " ".join(dual["covers"]))

        # Specialty pools: pipeline-style single plan is stable for FB+IG reuse.
        massage_day = [
            Event(
                id=403,
                title="Therapeutic Massage",
                start_date="2026-08-03 13:00:00",
                end_date="2026-08-03 15:00:00",
                url="https://shopsacredground.com/book/massage/",
            ),
            Event(
                id=404,
                title="Tarot with Tina",
                start_date="2026-08-03 12:00:00",
                end_date="2026-08-03 17:00:00",
                url="https://shopsacredground.com/book/tina/",
            ),
        ]
        m_day = date(2026, 8, 3)
        m_shared = images.plan_image(
            massage_day, "today", day=m_day, platform="facebook"
        )
        self.assertEqual(m_shared.rule, "massage")
        self.assertEqual(
            images.plan_image(
                massage_day, "today", day=m_day, platform="facebook"
            ).url,
            m_shared.url,
        )

        sound = [
            Event(
                id=405,
                title="Gong Sound Bath",
                start_date="2026-09-07 19:00:00",
                end_date="2026-09-07 20:30:00",
                url="https://shopsacredground.com/events/gong/",
            ),
            Event(
                id=406,
                title="Tarot with Tina",
                start_date="2026-09-07 12:00:00",
                end_date="2026-09-07 17:00:00",
                url="https://shopsacredground.com/book/tarot/",
            ),
        ]
        s_day = date(2026, 9, 7)
        s_shared = images.plan_image(sound, "today", day=s_day, platform="facebook")
        self.assertEqual(s_shared.rule, "sound_healing")
        self.assertEqual(
            images.plan_image(sound, "today", day=s_day, platform="facebook").url,
            s_shared.url,
        )

        # Night week_ahead: pipeline plans once — same plate reused on FB+IG.
        night = date(2026, 8, 5)
        n_shared = nighttime_plan(night, platform="facebook")
        self.assertTrue(n_shared.get("image_url"))
        n_again = nighttime_plan(night, platform="facebook")
        self.assertEqual(n_shared.get("image_url"), n_again.get("image_url"))

        wa_shared = images.plan_image([], "week_ahead", day=night, platform="facebook")
        self.assertEqual(
            images.plan_image([], "week_ahead", day=night, platform="facebook").url,
            wa_shared.url,
        )

        # Pipeline wiring: Today + meditation drafts share one image across platforms
        self._add_approved_flyer("2026-08-04", "2026-08-05")
        as_of = datetime(2026, 8, 4, 10, 0, tzinfo=ZoneInfo("America/Chicago"))
        result = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertTrue(result["ok"])
        drafts = store.list_drafts()
        today_fb = next(
            d
            for d in drafts
            if d["campaign"] == "today" and d["platform"] == "facebook"
        )
        today_ig = next(
            d
            for d in drafts
            if d["campaign"] == "today" and d["platform"] == "instagram"
        )
        self.assertTrue(today_fb["image"]["url"])
        self.assertEqual(today_fb["image"]["url"], today_ig["image"]["url"])

        tm_fb = next(
            d
            for d in drafts
            if d["campaign"] == "tuesday_meditation" and d["platform"] == "facebook"
        )
        tm_ig = next(
            d
            for d in drafts
            if d["campaign"] == "tuesday_meditation" and d["platform"] == "instagram"
        )
        self.assertEqual(tm_fb["image"]["url"], tm_ig["image"]["url"])

        # Usage ledger records one shared today row (no per-platform split)
        usage = images.load_image_usage()
        today_rows = [
            h
            for h in usage.get("history") or []
            if h.get("campaign") == "today" and h.get("date") == "2026-08-04"
        ]
        self.assertGreaterEqual(len(today_rows), 1)
        self.assertEqual(today_rows[0].get("url"), today_fb["image"]["url"])

    def test_week_ahead_night_opener_is_singular(self) -> None:
        """Founder Aug 10 2026: one night tagline (not a rotating opener pool)."""
        from marketing import captions
        from marketing.models import Event
        from marketing.paths import voice

        tagline = (
            "As evening settles over the shop, we’re reminded tomorrow is another day—"
            "and there’s much more to come."
        )
        openers = list(voice().get("week_ahead_openers") or [])
        self.assertEqual(openers, [tagline])
        self.assertEqual(captions._week_ahead_opener("any-seed"), tagline)
        self.assertEqual(captions._week_ahead_opener("other-seed"), tagline)

        event = Event(
            id=1,
            title="Tarot with Adie",
            start_date="2026-08-11 12:00:00",
            end_date="2026-08-11 17:00:00",
            url="https://shopsacredground.com/book/adie/",
        )
        text = captions.caption_week_ahead([event], "facebook", date(2026, 8, 10))["text"]
        self.assertTrue(text.startswith(tagline + "\n\n"))
        self.assertNotIn("plenty coming up", text)
        self.assertNotIn("plenty to look forward to", text)
        self.assertIn("Observatory", text)
        self.assertIn("Library", text)
        self.assertNotIn("Holistic Fair", text)

    def test_holistic_fair_lists_with_observatory_library_and_comments(self) -> None:
        """Founder Sep 27: Holistic Fair sits with Observatory/Library at night,
        and in first comments for morning + afternoon — not Oct 10 afternoon/night."""
        from marketing import captions
        from marketing.models import Event

        event = Event(
            id=1,
            title="Tarot with Adie",
            start_date="2026-10-02 12:00:00",
            end_date="2026-10-02 17:00:00",
            url="https://shopsacredground.com/book/adie/",
        )
        deal = "$5 off"
        call_now = "Call Now To Book 847-749-3922"
        night = captions.caption_week_ahead(
            [event], "facebook", date(2026, 10, 1)
        )
        self.assertIn("Observatory", night["text"])
        self.assertIn("Library", night["text"])
        self.assertIn("Holistic Fair", night["text"])
        self.assertIn("12–6pm", night["text"])
        self.assertIn(deal, night["text"])
        self.assertIn(call_now, night["text"])
        self.assertLess(
            night["text"].find("another day"),
            night["text"].find("Holistic Fair"),
        )
        self.assertLess(
            night["text"].find("Holistic Fair"),
            night["text"].find("Tarot with Adie"),
        )
        self.assertLess(
            night["text"].find("Holistic Fair"),
            night["text"].find("Observatory"),
        )
        self.assertIn("Holistic Fair", night["social_proof"].get("first_comment") or "")
        self.assertIn(deal, night["social_proof"].get("first_comment") or "")
        self.assertIn(call_now, night["social_proof"].get("first_comment") or "")

        morning = captions.caption_today(
            [event],
            "facebook",
            date(2026, 10, 6),
            today_events=[event],
            publish_day=date(2026, 10, 5),
        )
        afternoon = captions.caption_afternoon_spotlight(
            event, "instagram", date(2026, 10, 5)
        )
        for cap in (morning, afternoon):
            self.assertIn("Holistic Fair", cap["text"])
            self.assertIn(deal, cap["text"])
            self.assertIn(call_now, cap["text"])
            self.assertIn(
                "Holistic Fair", cap["social_proof"].get("first_comment") or ""
            )
            self.assertIn("October 10", cap["social_proof"].get("first_comment") or "")
            self.assertIn("12–6pm", cap["social_proof"].get("first_comment") or "")
            self.assertIn(deal, cap["social_proof"].get("first_comment") or "")
            self.assertIn(call_now, cap["social_proof"].get("first_comment") or "")
        self.assertLess(
            morning["text"].find("Holistic Fair"),
            morning["text"].find("Today at Sacred Ground"),
        )
        self.assertLess(
            afternoon["text"].find("Holistic Fair"),
            afternoon["text"].find("shopsacredground.com/book/adie"),
        )

        fair_morning = captions.caption_today(
            [],
            "facebook",
            date(2026, 10, 11),
            today_events=[event],
            publish_day=date(2026, 10, 10),
        )
        self.assertIn("Holistic Fair", fair_morning["text"])
        self.assertIn(deal, fair_morning["social_proof"].get("first_comment") or "")
        self.assertIn(call_now, fair_morning["social_proof"].get("first_comment") or "")

        fair_day_event = Event(
            id=2,
            title="Lita Sacred Besom",
            start_date="2026-10-11 15:00:00",
            end_date="2026-10-11 16:30:00",
            url="https://shopsacredground.com/book/lita/",
        )
        oct10_afternoon = captions.caption_afternoon_spotlight(
            fair_day_event, "instagram", date(2026, 10, 10)
        )
        oct10_night = captions.caption_week_ahead(
            [fair_day_event], "facebook", date(2026, 10, 10)
        )
        for cap in (oct10_afternoon, oct10_night):
            self.assertNotIn("Holistic Fair", cap["text"])
            self.assertNotIn(deal, cap["text"])
            self.assertNotIn(call_now, cap["text"])
            self.assertNotIn(
                "Holistic Fair", cap["social_proof"].get("first_comment") or ""
            )
            self.assertNotIn(deal, cap["social_proof"].get("first_comment") or "")
            self.assertNotIn(call_now, cap["social_proof"].get("first_comment") or "")
        self.assertIn("Observatory", oct10_night["text"])
        self.assertIn("Library", oct10_night["text"])

        after = captions.caption_week_ahead(
            [event], "facebook", date(2026, 10, 11)
        )
        self.assertIn("Observatory", after["text"])
        self.assertIn("Library", after["text"])
        self.assertNotIn("Holistic Fair", after["text"])
        self.assertNotIn(
            "Holistic Fair", after["social_proof"].get("first_comment") or ""
        )

    def test_holistic_fair_dec12_on_every_post_through_fair_week(self) -> None:
        """Founder Dec 7 2026: Holistic Fair Dec 12 on every post Dec 7–12."""
        from marketing import captions
        from marketing.models import Event

        event = Event(
            id=1,
            title="Keeper of the Cards: Robert",
            start_date="2026-12-08 15:00:00",
            end_date="2026-12-08 20:00:00",
            url="https://shopsacredground.com/book/robert/",
        )
        call_now = "Call Now To Book 847-749-3922"
        fair_url = "https://shopsacredground.com/event/holiday-fair/"
        hours = "12–5:30pm"

        night = captions.caption_week_ahead(
            [event], "facebook", date(2026, 12, 7)
        )
        self.assertIn("Holistic Fair", night["text"])
        self.assertIn(hours, night["text"])
        self.assertIn(call_now, night["text"])
        self.assertIn(fair_url, night["text"])
        self.assertLess(
            night["text"].find("Fourth night") if "Fourth night" in night["text"] else 0,
            night["text"].find("Holistic Fair"),
        )
        self.assertLess(
            night["text"].find("Holistic Fair"),
            night["text"].find("Observatory"),
        )
        self.assertIn("Holistic Fair", night["social_proof"].get("first_comment") or "")

        morning = captions.caption_today(
            [event],
            "facebook",
            date(2026, 12, 8),
            today_events=[event],
            publish_day=date(2026, 12, 7),
        )
        afternoon = captions.caption_afternoon_spotlight(
            event, "instagram", date(2026, 12, 7)
        )
        tuesday = captions.caption_tuesday_meditation("facebook", date(2026, 12, 8))
        for cap in (morning, afternoon, tuesday):
            self.assertIn("Holistic Fair", cap["text"])
            self.assertIn(hours, cap["text"])
            self.assertIn(call_now, cap["text"])
            self.assertIn(fair_url, cap["text"])
            self.assertIn(
                "Holistic Fair", cap["social_proof"].get("first_comment") or ""
            )
            self.assertIn(hours, cap["social_proof"].get("first_comment") or "")

        fair_morning = captions.caption_today(
            [event],
            "facebook",
            date(2026, 12, 12),
            today_events=[event],
            publish_day=date(2026, 12, 12),
        )
        self.assertIn("Holistic Fair", fair_morning["text"])
        self.assertIn(
            "Holistic Fair", fair_morning["social_proof"].get("first_comment") or ""
        )

        fair_day_afternoon = captions.caption_afternoon_spotlight(
            event, "instagram", date(2026, 12, 12)
        )
        fair_day_night = captions.caption_week_ahead(
            [event], "facebook", date(2026, 12, 12)
        )
        for cap in (fair_day_afternoon, fair_day_night):
            self.assertNotIn("Holistic Fair", cap["text"])
            self.assertNotIn(
                "Holistic Fair", cap["social_proof"].get("first_comment") or ""
            )

        after = captions.caption_week_ahead(
            [event], "facebook", date(2026, 12, 13)
        )
        self.assertNotIn("Holistic Fair", after["text"])
        self.assertNotIn(
            "Holistic Fair", after["social_proof"].get("first_comment") or ""
        )

    def test_week_ahead_closers_pool_and_day_rotation(self) -> None:
        from marketing import captions
        from marketing.paths import voice

        closers = list(voice().get("week_ahead_closers") or [])
        self.assertGreaterEqual(len(closers), 30)
        self.assertEqual(len(closers), len(set(closers)), "closers must be unique")
        door = "The door is always open...we will leave the light on"
        self.assertIn(door, closers)
        self.assertEqual(closers.count(door), 1)

        # Day-ordinal rotation: consecutive nights differ; same night is stable
        a = captions._week_ahead_closer("x", day=date(2026, 8, 5))
        b = captions._week_ahead_closer("y", day=date(2026, 8, 6))
        c = captions._week_ahead_closer("z", day=date(2026, 8, 5))
        self.assertEqual(a, c)
        self.assertNotEqual(a, b)
        # Across 30 nights we cover the full pool (or at least many distinct)
        picked = {
            captions._week_ahead_closer("n", day=date(2026, 8, 1) + timedelta(days=i))
            for i in range(30)
        }
        self.assertEqual(len(picked), 30)

    def test_stale_week_ahead_draft_detected(self) -> None:
        from marketing import store

        stale = {
            "campaign": "week_ahead",
            "events": [
                {"start_date": "2026-08-06 12:00:00"},
                {"start_date": "2026-08-07 12:00:00"},
                {"start_date": "2026-08-08 12:00:00"},
            ],
            "image": {
                "rule": "week_ahead_exterior",
                "url": "https://shopsacredground.com/wp-content/uploads/Screenshot-2026-03-05-at-9.20.15-AM.png",
            },
        }
        fresh = {
            "campaign": "week_ahead",
            "events": [
                {"start_date": "2026-08-06 12:00:00"},
                {"start_date": "2026-08-07 12:00:00"},
            ],
            "image": {
                "rule": "week_ahead_creative_milky_way",
                "url": "https://shopsacredground.com/wp-content/uploads/sg-night-creative-milky-way.png",
            },
        }
        self.assertTrue(store.is_stale_week_ahead_draft(stale, 2))
        self.assertFalse(store.is_stale_week_ahead_draft(fresh, 2))

    def test_morning_flyer_no_price_rule(self) -> None:
        from marketing import morning_flyers as mf
        from marketing.models import Event

        self.assertTrue(mf.text_has_price("$99"))
        self.assertTrue(mf.text_has_price("Sessions from $55"))
        self.assertTrue(mf.text_has_price("ticket: $20"))
        self.assertFalse(mf.text_has_price("Free Community Meditation"))
        self.assertFalse(mf.text_has_price("Reflexology Reset with Cheryl"))

        priced = Event(
            id=1,
            title="The Reflexology Reset",
            start_date="2026-08-07 11:00:00",
            end_date="2026-08-07 15:00:00",
            url="https://shopsacredground.com/cheryl-2/",
            cost="$99",
        )
        copy = mf.build_flyer_copy(date(2026, 8, 7), [priced])
        blob = " ".join(
            [copy["label"], *copy["covers"], *copy["lines"], copy["primary"], priced.cost]
        )
        # Graphic copy must be price-free even when Event.cost is set.
        self.assertFalse(mf.text_has_price(copy["label"]))
        for part in copy["covers"] + copy["lines"] + [copy["primary"]]:
            self.assertFalse(mf.text_has_price(part), part)
        prompt = mf.build_generation_prompt(date(2026, 8, 7), copy)
        self.assertIn("do NOT include any prices", prompt)
        self.assertIn("Thursday-style", prompt)
        self.assertIn("VARIANT A / Facebook", prompt)
        prompt_b = mf.build_generation_prompt(
            date(2026, 8, 7), copy, variant=mf.VARIANT_B
        )
        self.assertIn("VARIANT B / Instagram", prompt_b)
        self.assertIn("MORE visual pop", prompt_b)
        self.assertIn("flat washes", prompt_b)
        self.assertIn("COLOR ENERGY", prompt_b)
        self.assertIn("jewel tones", prompt_b)
        self.assertIn("do NOT include any prices", prompt_b)
        self.assertIn("COLOR ENERGY", prompt)
        # Visual-energy gate rejects drab muddy plates; gold standard passes.
        from PIL import Image

        drab_path = os.path.join(self._tmpdir, "drab-muddy.png")
        Image.new("RGB", (1080, 1080), (40, 28, 48)).save(drab_path)
        self.assertFalse(mf.flyer_passes_visual_energy(drab_path))
        gold = os.path.join(
            ROOT, "assets", "sg-morning-flyer-2026-08-06-today-collage.png"
        )
        if os.path.isfile(gold):
            self.assertTrue(mf.flyer_passes_visual_energy(gold))
        # Multi-event → thursday_cards; single-event days may roll artistic.
        self.assertEqual(
            mf.choose_layout_style(date(2026, 8, 7), [priced]),
            mf.LAYOUT_THURSDAY,
        )
        artistic_day = date(2026, 8, 12)  # ordinal % 4 == 0
        self.assertEqual(
            mf.choose_layout_style(artistic_day, [priced]),
            mf.LAYOUT_ARTISTIC,
        )
        art_prompt = mf.build_generation_prompt(
            artistic_day, copy, layout=mf.LAYOUT_ARTISTIC
        )
        self.assertIn("artistic single-event hero", art_prompt)
        self.assertIn("do NOT include any prices", art_prompt)
        # cost itself is priced — we only assert flyer fields
        self.assertTrue(mf.text_has_price(priced.cost))
        self.assertNotIn(priced.cost, copy["label"])
        self.assertNotIn("$", " ".join(copy["covers"] + copy["lines"]))

        with self.assertRaises(ValueError):
            mf.assert_price_free("Book for $55 today")

    def test_morning_flyer_ensure_empty_day_and_prebranded(self) -> None:
        from marketing import images, morning_flyers as mf

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()
        images.morning_flyers.cache_clear()

        empty_day = date(2026, 9, 15)
        # Dev-only PIL preview may create a local stub; publish still blocked until
        # a real mixed-pool AI URL is wired (Founder Aug 25 navy-PIL incident).
        info = mf.ensure_flyer_for_day(
            empty_day, [], force=True, allow_pil_preview=True
        )
        self.assertEqual(info["action"], "created")
        self.assertTrue(info["needs_upload"])
        entry = info["entry"]
        self.assertTrue(entry.get("prebranded"))
        self.assertTrue(entry.get("empty_day"))
        self.assertIn("visit", (entry.get("label") or "").lower())
        self.assertTrue(os.path.isfile(info["local"]))
        # Banned PIL stub must not be selectable for publish yet.
        self.assertEqual(
            mf.select_flyer_url_for_platform(entry, "facebook"), ("", False)
        )

        # Date-keyed selection only when public URL is set.
        plan_no_url = images.plan_image([], "today", day=empty_day)
        self.assertNotEqual(plan_no_url.rule, "morning_flyer")

        mf.set_flyer_url(
            empty_day,
            "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-test-visit-a.png",
            media_id=99999,
            platform="facebook",
        )
        # Legacy IG URL is ignored in single-image mode.
        mf.set_flyer_url(
            empty_day,
            "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-test-visit-b.png",
            media_id=99998,
            platform="instagram",
        )
        images.morning_flyers.cache_clear()
        plan = images.plan_image([], "today", day=empty_day, platform="facebook")
        self.assertEqual(plan.rule, "morning_flyer")
        self.assertTrue(plan.prebranded)
        self.assertTrue(images.skip_brand_overlays(plan))
        plan_ig = images.plan_image([], "today", day=empty_day, platform="instagram")
        self.assertEqual(plan.url, plan_ig.url)
        self.assertIn("visit-a", plan.url or "")

        # Existing day is not regenerated without --force
        again = mf.ensure_flyer_for_day(empty_day, [], force=False)
        self.assertIn(again["action"], ("exists", "scheduled_skip"))
        self.assertFalse(again["needs_upload"])

    def test_ensure_skips_invent_when_day_already_scheduled(self) -> None:
        from marketing import morning_flyers as mf

        day = date(2026, 10, 3)
        mf.register_flyer(
            day,
            local="assets/queued.jpg",
            url="https://shopsacredground.com/wp-content/uploads/queued-morning.jpg",
            media_id=1,
            copy={"label": "Queued", "covers": ["Tarot with Adie"], "lines": []},
            events=[],
        )
        data = mf.load_flyers_config()
        data["flyers"][day.isoformat()]["visual_style"] = "surprise_where_landed"
        data["flyers"][day.isoformat()]["founder_approved"] = True
        mf.save_flyers_config(data)

        info = mf.ensure_flyer_for_day(day, [], force=False)
        self.assertEqual(info["action"], "scheduled_skip")
        self.assertEqual(info.get("reason"), "already_scheduled")
        self.assertFalse(info.get("needs_ai_generation"))
        self.assertEqual(info["entry"].get("visual_style"), "surprise_where_landed")
        self.assertTrue(mf.today_auto_publish_allowed(day))

        held = date(2026, 10, 4)
        mf.register_flyer(
            held,
            local="assets/held.jpg",
            url="https://shopsacredground.com/wp-content/uploads/held-morning.jpg",
            media_id=2,
            copy={"label": "Held", "covers": ["Tarot with Adie"], "lines": []},
            events=[],
        )
        data = mf.load_flyers_config()
        data["flyers"][held.isoformat()]["awaiting_founder_review"] = True
        data["flyers"][held.isoformat()]["founder_approved"] = True
        mf.save_flyers_config(data)
        held_info = mf.ensure_flyer_for_day(held, [], force=False)
        self.assertEqual(held_info["action"], "scheduled_skip")
        self.assertEqual(held_info.get("reason"), "held")
        self.assertFalse(mf.today_auto_publish_allowed(held))

    def test_config_morning_flyers_price_free(self) -> None:
        """Repo morning_flyers.json labels/covers must never carry $ prices."""
        from marketing import morning_flyers as mf

        # Read the real committed config (not the tmp copy).
        real = os.path.join(ROOT, "config", "morning_flyers.json")
        with open(real, encoding="utf-8") as fh:
            import json

            data = json.load(fh)
        self.assertTrue(data.get("flyers"))
        for day_key, entry in (data.get("flyers") or {}).items():
            bits = [str(entry.get("label") or "")]
            bits.extend(str(c) for c in (entry.get("covers") or []))
            for b in bits:
                self.assertFalse(
                    mf.text_has_price(b),
                    f"{day_key} has price-like text: {b!r}",
                )
            # Single-image mode: resolve collapses to primary url unless opted in.
            fb, ig = mf.resolve_flyer_urls(entry)
            if fb:
                self.assertEqual(fb, ig)
                self.assertNotIn("$", fb)

    def test_morning_flyer_single_image_mode_shared_url(self) -> None:
        """generate-morning-flyers produces primary local; FB+IG share url."""
        from marketing import images, morning_flyers as mf
        from marketing.models import Event

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        self._drop_flyers("2026-09-20")

        day = date(2026, 9, 20)
        events = [
            Event(
                id=501,
                title="Tai Chi Gung with Sherry Gurley",
                start_date="2026-09-20 12:00:00",
                end_date="2026-09-20 13:00:00",
                url="https://shopsacredground.com/event/tai/",
            ),
            Event(
                id=502,
                title="Tarot with Adie",
                start_date="2026-09-20 12:00:00",
                end_date="2026-09-20 17:00:00",
                url="https://shopsacredground.com/event/adie/",
                cost="$55",
            ),
        ]
        info = mf.ensure_flyer_for_day(day, events, force=True, allow_pil_preview=True)
        self.assertEqual(info["action"], "created")
        entry = info["entry"]
        self.assertTrue(entry.get("local"))
        self.assertTrue(info.get("single_image_mode"))
        self.assertEqual(
            list(entry.get("covers") or []),
            [e.title for e in mf.pick_events_for_flyer(events)],
        )
        for part in entry.get("covers") or []:
            self.assertFalse(mf.text_has_price(part))
            self.assertNotIn("$", part)
        self.assertTrue(os.path.isfile(info["local"]))

        mf.set_flyer_url(
            day,
            "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-dual-a.png",
            media_id=90001,
            platform="facebook",
        )
        images.morning_flyers.cache_clear()
        # Single-image mode: same primary URL on FB+IG (do not exclude the shared URL).
        plan_fb = images.plan_image(events, "today", day=day, platform="facebook")
        plan_ig = images.plan_image(events, "today", day=day, platform="instagram")
        self.assertEqual(plan_fb.rule, "morning_flyer")
        self.assertEqual(plan_ig.rule, "morning_flyer")
        self.assertEqual(plan_fb.url, plan_ig.url)
        self.assertNotIn("$", plan_fb.url or "")
        self.assertNotIn("$", plan_ig.url or "")


    def test_social_proof_claims_and_badge_styles_rotate(self) -> None:
        """Email Options A/B/C shop-pride: claims + known badge styles."""
        from marketing import social_proof as sp

        sp.clear_social_proof_cache()
        self.assertTrue(sp.enabled())
        claims = sp.claims()
        self.assertGreaterEqual(len(claims), 3)
        joined = " ".join(claims).lower()
        self.assertIn("premier", joined)
        self.assertIn("#1 crystal shop", joined)
        self.assertIn("voted #1", joined)
        for c in claims:
            self.assertTrue(c.strip())
            low = c.lower()
            # Soften formal fake-award vibe
            self.assertNotIn("chicago reader", low)
            self.assertNotIn("best of 20", low)
            # Demoted playful lines should not be primary claims
            self.assertNotIn("talked-about", low)
            self.assertNotIn("#1 vibe", low)

        opts = sp.canonical_options()
        self.assertEqual(set(opts.keys()), {"A", "B", "C"})
        # Founder Aug 13 ~9:13am CT: no weekday→option map; slot_rotation instead
        self.assertIsNone(sp.social_proof_config().get("day_assignment"))
        slots = sp.daily_slot_options()
        self.assertEqual(slots.get("today"), "A")
        self.assertEqual(slots.get("afternoon_spotlight"), "B")
        self.assertEqual(slots.get("week_ahead"), "C")
        self.assertIn("tuesday_meditation", sp.always_option_b_campaigns())

        styles = sp.badge_styles()
        self.assertTrue(styles)
        for s in styles:
            self.assertIn(s, sp.BADGE_STYLES)

        # Slot map is deterministic by campaign (same day → distinct A/B/C)
        day = "2026-08-13"
        self.assertEqual(sp.resolve_option_id(day_key=day, campaign="today"), "A")
        self.assertEqual(
            sp.resolve_option_id(day_key=day, campaign="afternoon_spotlight"), "B"
        )
        self.assertEqual(sp.resolve_option_id(day_key=day, campaign="week_ahead"), "C")
        self.assertEqual(
            sp.resolve_option_id(day_key=day, campaign="tuesday_meditation"), "B"
        )
        # FB + IG same option for the same campaign slot
        plan_fb = sp.plan_for_post(
            campaign="today", platform="facebook", day_key=day
        )
        plan_ig = sp.plan_for_post(
            campaign="today", platform="instagram", day_key=day
        )
        self.assertEqual(plan_fb.get("option"), "A")
        self.assertEqual(plan_ig.get("option"), "A")
        self.assertIn("Premier", plan_fb.get("claim") or "")
        aft = sp.plan_for_post(
            campaign="afternoon_spotlight", platform="facebook", day_key=day
        )
        night = sp.plan_for_post(
            campaign="week_ahead", platform="facebook", day_key=day
        )
        tue = sp.plan_for_post(
            campaign="tuesday_meditation", platform="facebook", day_key=day
        )
        self.assertEqual(aft.get("option"), "B")
        self.assertEqual(night.get("option"), "C")
        self.assertEqual(tue.get("option"), "B")
        self.assertIn("#1 Crystal Shop", aft.get("claim") or "")
        self.assertIn("Voted #1", night.get("claim") or "")

        style_seen = {sp.pick_badge_style(f"sty-{i}") for i in range(40)}
        self.assertGreaterEqual(len(style_seen), 2)

        plan = sp.plan_for_post(
            campaign="today", platform="facebook", day_key="2026-08-11"
        )
        self.assertTrue(plan.get("claim"))
        self.assertEqual(plan.get("option"), "A")
        self.assertIn(plan.get("mode"), ("caption", "first_comment", "both"))
        # Founder Aug 14: first comment is never skipped on FB/IG.
        self.assertTrue(plan.get("in_first_comment"))
        self.assertTrue(plan.get("first_comment"))

    def test_social_proof_always_attaches_first_comment_even_caption_mode(self) -> None:
        """Placement may prefer caption, but FB/IG still get firstComment."""
        from marketing import publish, social_proof as sp

        sp.clear_social_proof_cache()
        # Aug 14 today+facebook was historically caption-only before the fix.
        plan = sp.plan_for_post(
            campaign="today", platform="facebook", day_key="2026-08-14"
        )
        self.assertTrue(plan.get("in_first_comment"), plan)
        self.assertIn("Premier", plan.get("first_comment") or "")

        draft = {
            "id": "test-always-fc",
            "fingerprint": "today|2026-08-14|facebook|1",
            "platform": "facebook",
            "timezone": "America/Chicago",
            "caption": {
                "text": "Hello\n\n#SacredGround",
                "social_proof": {
                    "mode": "caption",
                    "claim": plan["claim"],
                    "in_caption": True,
                    "in_first_comment": False,  # legacy draft shape
                    "first_comment": "",
                },
            },
            "image": {"url": "https://example.com/x.png"},
            "schedule_recommendation": {
                "recommended_at": "2026-08-14T09:00:00-05:00"
            },
        }
        payload = publish.schedule_payload(draft)
        plat = payload["platforms"][0]
        self.assertEqual(
            (plat.get("platformSpecificData") or {}).get("firstComment"),
            plan["claim"],
        )

    def test_social_proof_weaves_caption_and_first_comment_payload(self) -> None:
        from marketing import captions, publish, social_proof as sp
        from marketing.models import Event

        sp.clear_social_proof_cache()
        day = date(2026, 8, 11)
        ev = Event(
            id=42,
            title="Amber | Customized Therapeutic Massage Sessions",
            start_date="2026-08-11 12:00:00",
            end_date="2026-08-11 17:00:00",
            url="https://shopsacredground.com/book/amber/",
        )
        cap = captions.caption_afternoon_spotlight(ev, "instagram", day)
        self.assertIn("social_proof", cap)
        meta = cap["social_proof"]
        self.assertTrue(meta.get("claim"))
        if meta.get("in_caption"):
            self.assertIn(meta["claim"].rstrip("."), cap["text"])
        if meta.get("in_first_comment"):
            draft = {
                "id": "test-sp",
                "fingerprint": "afternoon_spotlight|2026-08-11|instagram|42",
                "platform": "instagram",
                "timezone": "America/Chicago",
                "caption": cap,
                "image": {"url": "https://example.com/x.png"},
                "schedule_recommendation": {
                    "recommended_at": "2026-08-11T17:00:00-05:00"
                },
            }
            # Force a first-comment plan for payload check
            cap2 = dict(cap)
            cap2["social_proof"] = {
                **meta,
                "in_first_comment": True,
                "first_comment": meta["claim"],
            }
            draft["caption"] = cap2
            payload = publish.schedule_payload(draft)
            plat = payload["platforms"][0]
            self.assertEqual(
                (plat.get("platformSpecificData") or {}).get("firstComment"),
                meta["claim"],
            )

    def test_afternoon_date_plate_overrides_event_featured(self) -> None:
        """Founder-locked afternoon plate wins over TEC thumbnail."""
        import json
        from marketing import images
        from marketing.models import Event

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()
        day = date(2026, 9, 9)
        pin_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "sg-afternoon-spotlight-2026-09-09-99-portal-veil.jpg"
        )
        event_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "some-tec-thumb-unused.jpg"
        )
        plates_path = os.path.join(self._tmpdir, "afternoon_spotlight_plates.json")
        with open(plates_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "prebranded_default": True,
                    "plates": {
                        "2026-09-09": {
                            "label": "9/9 Portal veil",
                            "url": pin_url,
                            "prebranded": True,
                            "do_not_publish": False,
                        }
                    },
                },
                fh,
            )
        prev_path = images.AFTERNOON_PLATES_PATH
        images.AFTERNOON_PLATES_PATH = plates_path
        images.afternoon_spotlight_plates.cache_clear()
        try:
            ev = Event(
                id=99901,
                title="Keeper of the Cards: Robert",
                start_date="2026-09-09 13:00:00",
                end_date="2026-09-09 19:00:00",
                url="https://shopsacredground.com/events/robert/",
                image_url=event_url,
            )
            plan = images.plan_image(
                [ev],
                "afternoon_spotlight",
                day=day,
                platform="facebook",
            )
            self.assertEqual(plan.rule, "afternoon_spotlight_plate")
            self.assertEqual(plan.url, pin_url)
            self.assertTrue(plan.prebranded)
            self.assertNotEqual(plan.url, event_url)
        finally:
            images.AFTERNOON_PLATES_PATH = prev_path
            images.afternoon_spotlight_plates.cache_clear()

    def test_afternoon_never_reuses_morning_celestial_or_same_url(self) -> None:
        """Founder 2026-08-12: afternoon must not ship the morning plate."""
        from marketing import images
        from marketing.models import Event

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()
        day = date(2026, 8, 12)
        morning_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "sg-morning-celestial-2026-08-12-solar-eclipse.png"
        )
        event_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "sg-afternoon-eve-quantum-firehorse-2026-08-13.jpg"
        )
        images.record_image_use(
            day=day,
            url=morning_url,
            rule="celestial_morning",
            campaign="today",
        )
        ev = Event(
            id=22654,
            title="Quantum Manifesting with FireHorse Energy with Eve",
            start_date="2026-08-13 19:00:00",
            end_date="2026-08-13 21:00:00",
            url="https://shopsacredground.com/eve-quantum-class/",
            image_url=event_url,
        )
        plan = images.plan_image(
            [ev],
            "afternoon_spotlight",
            day=day,
            platform="facebook",
            exclude_urls=[morning_url],
        )
        self.assertEqual(plan.rule, "event_featured")
        self.assertEqual(plan.url, event_url)
        self.assertNotEqual(plan.url, morning_url)
        # Lifetime never-reuse includes same-day morning URL.
        blocked = images.cooldown_blocked_urls(day)
        self.assertIn(morning_url, blocked)
        self.assertTrue(images.never_reuse_urls())

    def test_never_reuse_blocks_prior_eve_flyer_next_day(self) -> None:
        """Founder FINAL: tomorrow cannot re-ship today's Eve afternoon flyer."""
        from marketing import images
        from marketing.models import Event

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()
        wed = date(2026, 8, 12)
        thu = date(2026, 8, 13)
        eve_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "sg-afternoon-eve-quantum-firehorse-2026-08-13.jpg"
        )
        images.record_image_use(
            day=wed,
            url=eve_url,
            rule="event_featured",
            campaign="afternoon_spotlight",
        )
        blocked = images.cooldown_blocked_urls(thu)
        self.assertIn(eve_url, blocked)
        ev = Event(
            id=22654,
            title="Quantum Manifesting with FireHorse Energy with Eve",
            start_date="2026-08-13 19:00:00",
            end_date="2026-08-13 21:00:00",
            url="https://shopsacredground.com/eve-quantum-class/",
            image_url=eve_url,
        )
        plan = images.plan_image(
            [ev],
            "afternoon_spotlight",
            day=thu,
            platform="facebook",
        )
        self.assertNotEqual(plan.url, eve_url)
        if plan.rule == "reuse_blocked":
            self.assertIsNone(plan.url)
            self.assertIn("NEVER-REUSE", plan.recommendation)
        else:
            self.assertTrue(plan.url)
            self.assertNotIn(plan.url, blocked)

    def test_tarot_death_card_never_on_social(self) -> None:
        """Founder FINAL Sep 12 2026: Death card never rotates onto social."""
        from marketing import images
        from marketing.models import Event

        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.image_rules.cache_clear()

        death = (
            "https://shopsacredground.com/wp-content/uploads/"
            "5D89500F-D388-47AF-A46C-E08EE1B5EAD0.png"
        )
        death_collage = "https://shopsacredground.com/wp-content/uploads/tarot-6.png"
        death_named = (
            "https://shopsacredground.com/wp-content/uploads/"
            "ai-generated-Sacred-Ground-Tarot-DEATH-Rom-1788890685.jpg"
        )
        self.assertTrue(images.is_banned_social_image_url(death))
        self.assertTrue(images.is_banned_social_image_url(death_collage))
        self.assertTrue(images.is_banned_social_image_url(death_named))
        self.assertTrue(images.is_banned_social_image_url(
            "https://shopsacredground.com/wp-content/uploads/13-death-2.png"
        ))
        death_obs = (
            "https://shopsacredground.com/wp-content/uploads/"
            "D37816E2-4108-4A9D-8DD3-CE54147BCD68-1.png"
        )
        self.assertTrue(images.is_banned_social_image_url(death_obs))
        self.assertFalse(
            images.is_banned_social_image_url(
                "https://shopsacredground.com/wp-content/uploads/tarot-5.png"
            )
        )

        tarot_urls = (images.image_rules().get("rules") or {}).get("tarot", {}).get(
            "urls"
        ) or []
        self.assertNotIn(death, tarot_urls)
        self.assertNotIn(death_obs, tarot_urls)

        blocked = images.cooldown_blocked_urls(date(2026, 9, 12))
        self.assertIn(death, blocked)

        ev = Event(
            id=99901,
            title="Tarot With Adie",
            start_date="2026-09-12 12:00:00",
            end_date="2026-09-12 17:00:00",
            url="https://shopsacredground.com/book/adie/",
            image_url=death,
        )
        plan_am = images.plan_image([ev], "today", day=date(2026, 9, 12))
        self.assertNotEqual(plan_am.url, death)
        plan_pm = images.plan_image(
            [ev], "afternoon_spotlight", day=date(2026, 9, 12), platform="facebook"
        )
        self.assertNotEqual(plan_pm.url, death)

        # Specialty pool with only Death must not return Death.
        picked = images._pick_from_urls(
            [death, death_collage],
            day=date(2026, 9, 12),
            blocked=set(),
        )
        self.assertIsNone(picked)

        tall_seven = (
            "https://shopsacredground.com/wp-content/uploads/"
            "73094F05-FA72-4FDC-A26C-7B67F30280BD.png"
        )
        tall_wheel = (
            "https://shopsacredground.com/wp-content/uploads/"
            "0199F264-B595-401E-9F01-5B2E2BF6DE63.png"
        )
        self.assertTrue(images.is_instagram_unsafe_url(tall_seven))
        self.assertTrue(images.is_instagram_unsafe_url(tall_wheel))
        tall_hanged = (
            "https://shopsacredground.com/wp-content/uploads/"
            "E1D69D85-BFBE-48B3-A050-C1C7EBD6261D.png"
        )
        self.assertTrue(images.is_instagram_unsafe_url(tall_hanged))
        self.assertNotIn(tall_seven, images.filter_social_eligible_urls([tall_seven, tall_wheel]))

    def test_social_proof_no_overlay_on_existing_inventory(self) -> None:
        """Founder cutover: never stamp badges onto finished plates; captions OK."""
        from marketing import morning_flyers as mf
        from marketing import social_proof as sp

        sp.clear_social_proof_cache()
        self.assertTrue(sp.never_overlay_existing())
        self.assertTrue(sp.only_on_newly_generated())
        self.assertFalse(sp.should_badge_morning("any-seed"))
        self.assertFalse(sp.should_badge_night(seed="any-seed", mode="creative"))
        self.assertFalse(sp.should_badge_night(seed="cel", mode="celestial"))
        self.assertIsNone(
            sp.apply_badge_to_path(
                "assets/sg-morning-flyer-2026-08-06-today-collage.png",
                seed="must-refuse",
            )
        )

        # NEW generation prompts MUST include designed-in pride brief (A/B/C).
        self.assertTrue(sp.designed_in_on_new_generation())
        self.assertTrue(sp.designed_in_required())
        brief = sp.designed_in_generation_brief(
            "new-flyer", day=date(2026, 8, 20), surface="morning", campaign="today"
        )
        self.assertIn("DESIGNED-IN SHOP PRIDE", brief)
        self.assertIn("REQUIRED", brief)
        self.assertIn("not a post-hoc", brief.lower())
        self.assertIn("Premier Crystal Store", brief)
        night_brief = sp.designed_in_generation_brief(
            "new-night", day=date(2026, 8, 20), surface="night", campaign="week_ahead"
        )
        self.assertIn("DESIGNED-IN SHOP PRIDE", night_brief)
        self.assertIn("Voted #1", night_brief)
        aft_brief = sp.designed_in_generation_brief(
            "new-aft",
            day=date(2026, 8, 20),
            surface="afternoon",
            campaign="afternoon_spotlight",
        )
        self.assertIn("afternoon event art", aft_brief)
        self.assertIn("#1 Crystal Shop", aft_brief)

        # Founder Aug 14 ~2:31pm CT: mixed pool + random pick + series limits + pride.
        pool = mf.active_mixed_pool()
        for required in (
                "magritte_floating_door",
                "folk_outsider_night",
                "davinci_storefront_sketch",
                "einstein_chalkboard_map",
                "thursday_cards_shop_made",
                "artistic_hero_shop_made",
        ):
            self.assertIn(required, pool)
        self.assertEqual(len(pool), len(set(pool)))
        self.assertNotIn("bauhaus_swiss_goldleaf", pool)
        self.assertNotIn("victorian_botanical_ledger", pool)
        lim = mf.series_limit_config()
        self.assertEqual(lim["max_consecutive_days"], 1)
        self.assertEqual(lim["rolling_window_days"], 7)
        self.assertEqual(lim["max_per_style_in_window"], 2)
        self.assertEqual(
            (lim.get("per_style_max_in_window") or {}).get("folk_outsider_night"),
            1,
        )
        self.assertIn("generic_mystic_ai_navy_template", lim["banned_ids"])
        self.assertIn("bauhaus_swiss_goldleaf", lim["banned_ids"])
        d0 = date(2026, 8, 16)
        pick = mf.choose_visual_style(d0, history={})
        self.assertIn(pick, pool)
        # Day-seeded: stable across calls.
        self.assertEqual(pick, mf.choose_visual_style(d0, history={}))
        # Consecutive block: yesterday Magritte → never Magritte today.
        no_mag = mf.choose_visual_style(
            d0,
            history={date(2026, 8, 15): "magritte_floating_door"},
        )
        self.assertNotEqual(no_mag, "magritte_floating_door")
        self.assertIn(no_mag, pool)
        # Rolling 7: Magritte already twice → skip Magritte.
        hist_week = {
            date(2026, 8, 10): "magritte_floating_door",
            date(2026, 8, 13): "magritte_floating_door",
            date(2026, 8, 15): "folk_outsider_night",
        }
        no_mag2 = mf.choose_visual_style(d0, history=hist_week)
        self.assertNotEqual(no_mag2, "magritte_floating_door")
        # Founder Aug 25 2026: folk max 1 in any rolling 7 — never again same week.
        self.assertFalse(
            mf.style_passes_series_limits(
                "folk_outsider_night",
                d0,
                {date(2026, 8, 12): "folk_outsider_night"},
            )
        )
        with self.assertRaises(ValueError):
            mf.choose_visual_style(
                d0, force="generic_mystic_ai_navy_template"
            )
        # Legacy Thursday approach stays in the mix (force path).
        self.assertEqual(
            mf.choose_visual_style(d0, force="thursday_cards_shop_made"),
            "thursday_cards_shop_made",
        )
        thu_prompt = mf.build_generation_prompt(
            date(2026, 8, 17),
            {"date_short": "Mon", "covers": ["A", "B"], "empty_day": False},
            visual_style="thursday_cards_shop_made",
        )
        self.assertIn("thursday_cards_shop_made", thu_prompt)
        self.assertIn("DESIGNED-IN SHOP PRIDE", thu_prompt)
        self.assertTrue(sp.option_on_image_text("B"))
        ein = mf.build_generation_prompt(
            date(2026, 8, 15),
            {"date_short": "Sat", "covers": ["A"], "empty_day": False},
            visual_style="einstein_chalkboard_map",
        )
        self.assertIn("einstein_chalkboard_map", ein)
        self.assertIn("READABILITY", ein)
        self.assertIn("Bauhaus", ein)

        prompt = mf.build_generation_prompt(
            date(2026, 8, 20),
            {
                "date_short": "Thu Aug 20",
                "covers": ["Tarot with Adie"],
                "empty_day": False,
            },
        )
        self.assertIn("DESIGNED-IN SHOP PRIDE", prompt)


    def test_witches_night_repeat_window_owns_5pm_and_lists_day_events(self) -> None:
        """Founder Oct 17: same TEC flyer every 5pm; that day's other events below."""
        import json
        from marketing import captions, images
        from marketing.models import Event

        witches_url = (
            "https://shopsacredground.com/wp-content/uploads/"
            "witches-night-sacred-ground.jpg"
        )
        plates_path = os.path.join(self._tmpdir, "afternoon_spotlight_plates.json")
        with open(plates_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "prebranded_default": True,
                    "repeat_windows": [
                        {
                            "id": "witches_night_2026",
                            "from": "2026-10-17",
                            "through": "2026-10-31",
                            "allow_repeat": True,
                            "list_day_events": True,
                            "url": witches_url,
                            "prebranded": True,
                            "spotlight_event_id": 32873,
                            "caption_opener": "Halloween night at Sacred Ground — Witches Night.",
                            "caption_body": (
                                "Saturday, October 31 · 7:00–10:00 PM\n"
                                "Mocktails. Mini spell-jar crafts.\n"
                                "https://shopsacredground.com/event/"
                                "witches-night-at-sacred-ground/"
                            ),
                        }
                    ],
                    "plates": {
                        "2026-10-17": {
                            "label": "superseded still",
                            "url": "https://shopsacredground.com/wp-content/uploads/17-Saturday.jpg",
                            "prebranded": True,
                        }
                    },
                },
                fh,
            )
        prev_path = images.AFTERNOON_PLATES_PATH
        usage_path = images.IMAGE_USAGE_PATH
        images.AFTERNOON_PLATES_PATH = plates_path
        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage.json")
        images.afternoon_spotlight_plates.cache_clear()
        images.image_rules.cache_clear()
        try:
            adie = Event(
                id=24045,
                title="Tarot with Adie",
                start_date="2026-10-17 11:00:00",
                end_date="2026-10-17 15:00:00",
                url="https://shopsacredground.com/book/adie/",
            )
            witches = Event(
                id=32873,
                title="Witches Night at Sacred Ground",
                start_date="2026-10-31 19:00:00",
                end_date="2026-10-31 22:00:00",
                url="https://shopsacredground.com/event/witches-night-at-sacred-ground/",
            )
            first = images.plan_image(
                [adie],
                "afternoon_spotlight",
                day=date(2026, 10, 17),
                platform="facebook",
            )
            self.assertEqual(first.rule, "afternoon_spotlight_plate")
            self.assertEqual(first.url, witches_url)
            images.record_image_use(
                day=date(2026, 10, 17),
                url=witches_url,
                rule="afternoon_spotlight_plate",
                campaign="afternoon_spotlight",
            )
            second = images.plan_image(
                [adie],
                "afternoon_spotlight",
                day=date(2026, 10, 18),
                platform="facebook",
            )
            self.assertEqual(second.url, witches_url)
            cap = captions.caption_afternoon_spotlight(
                witches,
                "facebook",
                date(2026, 10, 17),
                day_events=[adie, witches],
            )["text"]
            self.assertIn("Witches Night", cap)
            self.assertIn("Mocktails", cap)
            self.assertIn("Also today at Sacred Ground", cap)
            self.assertIn("Tarot with Adie", cap)
            self.assertNotIn("• Witches Night at Sacred Ground", cap)
            self.assertLess(cap.find("Witches Night"), cap.find("Tarot with Adie"))
            th = captions.caption_afternoon_spotlight(
                witches,
                "threads",
                date(2026, 10, 17),
                day_events=[adie, witches],
            )
            tt = captions.caption_afternoon_spotlight(
                witches,
                "tiktok",
                date(2026, 10, 18),
                day_events=[adie, witches],
            )
            self.assertIn("(Saturday 10/17)", th["hook"])
            self.assertIn("(Sunday 10/18)", tt["hook"])
            self.assertLessEqual(len(tt["hook"]), 90)
            self.assertNotEqual(th["hook"], tt["hook"])
        finally:
            images.AFTERNOON_PLATES_PATH = prev_path
            images.IMAGE_USAGE_PATH = usage_path
            images.afternoon_spotlight_plates.cache_clear()

    def test_repeat_window_alternates_skips_meditation_and_reminds(self) -> None:
        """Founder Dec 17: cycle 3 flyers on non-meditation days + expiry reminder."""
        import json
        from marketing import captions, images, slot_readiness

        url_a = "https://shopsacredground.com/wp-content/uploads/flyer-special-events.jpg"
        url_b = "https://shopsacredground.com/wp-content/uploads/flyer-regular-classes.jpg"
        url_c = "https://shopsacredground.com/wp-content/uploads/flyer-practitioners.jpg"
        tue_url = "https://shopsacredground.com/wp-content/uploads/tuesday-plate.jpg"
        plates_path = os.path.join(self._tmpdir, "afternoon_spotlight_plates_rot.json")
        with open(plates_path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "prebranded_default": True,
                    "skip_publish_dates": ["2026-12-25"],
                    "repeat_windows": [
                        {
                            "id": "old_no_remind",
                            "from": "2026-10-17",
                            "through": "2026-10-31",
                            "allow_repeat": True,
                            "url": "https://shopsacredground.com/wp-content/uploads/old.jpg",
                        },
                        {
                            "id": "winter_flyers",
                            "label": "Winter Flyers",
                            "from": "2026-12-17",
                            "through": "2027-01-31",
                            "skip_meditation_days": True,
                            "allow_repeat": True,
                            "list_day_events": True,
                            "remind_days_before": 7,
                            "prebranded": True,
                            "rotate": [
                                {
                                    "id": "special_events",
                                    "url": url_a,
                                    "caption_opener": "Special events coming up at Sacred Ground.",
                                    "caption_body": "Special workshops lineup.",
                                },
                                {
                                    "id": "regular_classes",
                                    "url": url_b,
                                    "caption_opener": "Our regular classes and monthly gatherings at Sacred Ground.",
                                    "caption_body": "Weekly offerings lineup.",
                                },
                                {
                                    "id": "practitioners",
                                    "url": url_c,
                                    "caption_opener": "Meet our practitioners at Sacred Ground.",
                                    "caption_body": "Practitioners schedule.",
                                },
                            ],
                        },
                    ],
                    "plates": {
                        "2026-12-22": {
                            "label": "Tuesday plate",
                            "url": tue_url,
                            "prebranded": True,
                        }
                    },
                },
                fh,
            )
        prev_path = images.AFTERNOON_PLATES_PATH
        usage_path = images.IMAGE_USAGE_PATH
        images.AFTERNOON_PLATES_PATH = plates_path
        images.IMAGE_USAGE_PATH = os.path.join(self._tmpdir, "state", "image_usage_rot.json")
        images.afternoon_spotlight_plates.cache_clear()
        images.image_rules.cache_clear()
        try:
            expected = [
                (date(2026, 12, 17), url_a),
                (date(2026, 12, 18), url_b),
                (date(2026, 12, 19), url_c),
                (date(2026, 12, 20), url_a),
                (date(2026, 12, 21), url_b),
                # Tue 22 is Community Meditation -> falls back to regular Tuesday plate
                (date(2026, 12, 22), tue_url),
                # Wed 23 resumes cycle cleanly -> C, Thu 24 -> A
                (date(2026, 12, 23), url_c),
                (date(2026, 12, 24), url_a),
                # Fri 25 is in skip_publish_dates -> Sat 26 resumes -> B
                (date(2026, 12, 26), url_b),
            ]
            for d, want_url in expected:
                plan = images.plan_image([], "afternoon_spotlight", day=d, platform="facebook")
                self.assertEqual(plan.url, want_url, f"mismatch on {d}")
                images.record_image_use(day=d, url=plan.url, rule=plan.rule or "", campaign="afternoon_spotlight")

            cap_a = captions.caption_afternoon_spotlight(None, "facebook", date(2026, 12, 17))["text"]
            cap_b = captions.caption_afternoon_spotlight(None, "facebook", date(2026, 12, 18))["text"]
            cap_c = captions.caption_afternoon_spotlight(None, "facebook", date(2026, 12, 19))["text"]
            self.assertIn("Special events coming up", cap_a)
            self.assertIn("Our regular classes", cap_b)
            self.assertIn("Meet our practitioners", cap_c)

            # Reminders: none on Dec 17, expiring_soon on Jan 24, expired on Feb 1
            self.assertEqual(slot_readiness.repeat_window_reminders(date(2026, 12, 17)), [])
            rem_soon = slot_readiness.repeat_window_reminders(date(2027, 1, 24))
            self.assertEqual(len(rem_soon), 1)
            self.assertEqual(rem_soon[0]["status"], "expiring_soon")
            self.assertEqual(rem_soon[0]["days_left"], 7)
            rem_exp = slot_readiness.repeat_window_reminders(date(2027, 2, 1))
            self.assertEqual(len(rem_exp), 1)
            self.assertEqual(rem_exp[0]["status"], "expired")
        finally:
            images.AFTERNOON_PLATES_PATH = prev_path
            images.IMAGE_USAGE_PATH = usage_path
            images.afternoon_spotlight_plates.cache_clear()


class TestBannedNavyPilNeverShips(unittest.TestCase):
    """Founder Aug 25 2026: pride-baked navy PIL reached FB/IG — never again."""

    @classmethod
    def setUpClass(cls) -> None:
        from marketing import morning_flyers as morning_flyers_mod
        from marketing.models import Event as EventModel

        cls.mf = morning_flyers_mod
        cls.Event = EventModel

    def setUp(self) -> None:
        tmpdir = tempfile.mkdtemp(prefix="sgma-navy-")
        self.addCleanup(shutil.rmtree, tmpdir, True)
        _isolate_flyers(self, tmpdir)

    def test_detector_flags_retired_aug25_pil(self):
        path = os.path.join(
            ROOT,
            "assets",
            "_retired",
            "banned-navy-pil",
            "sg-morning-flyer-2026-08-25-astrology-tarot.png",
        )
        self.assertTrue(os.path.isfile(path), path)
        self.assertTrue(self.mf.flyer_is_banned_mystic_navy_pil(path))

    def test_select_and_pride_refuse_banned_entry(self):
        path = "assets/_retired/banned-navy-pil/sg-morning-flyer-2026-08-25-astrology-tarot.png"
        entry = {
            "local": path,
            "url": (
                "https://media.zernio.com/media/"
                "x_sg-morning-flyer-2026-08-25-astrology-tarot-pride-2026-08-25.png"
            ),
            "generation_source": "pil_compositor_preview",
        }
        self.assertIsNotNone(self.mf.entry_publish_block_reason(entry))
        self.assertEqual(
            self.mf.entry_publish_block_reason(
                {
                    "url": "https://example.com/held.jpg",
                    "founder_approved": True,
                    "awaiting_founder_review": True,
                    "do_not_publish": False,
                }
            ),
            "awaiting_founder_review",
        )
        self.assertEqual(
            self.mf.select_flyer_url_for_platform(entry, "facebook"), ("", False)
        )
        self.assertIsNone(
            self.mf.bake_pride_band_new_asset(path, day=date(2026, 8, 25))
        )

    def test_leftover_stacked_cream_blocks_even_founder_approved(self):
        leftover = os.path.join(
            ROOT, "assets", "sg-morning-flyer-2026-11-15-pyramid.jpg"
        )
        clean = os.path.join(
            ROOT, "assets", "sg-morning-flyer-2026-11-15-pyramid-today.jpg"
        )
        self.assertTrue(os.path.isfile(leftover), leftover)
        self.assertTrue(os.path.isfile(clean), clean)
        self.assertGreater(self.mf.cream_band_height(leftover), 220)
        self.assertTrue(self.mf.flyer_has_leftover_stacked_cream(leftover))
        self.assertFalse(self.mf.flyer_has_leftover_stacked_cream(clean))
        blocked = self.mf.entry_publish_block_reason(
            {
                "local": "assets/sg-morning-flyer-2026-11-15-pyramid.jpg",
                "url": "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-2026-11-15-pyramid.jpg",
                "founder_approved": True,
            }
        )
        self.assertIsNotNone(blocked)
        self.assertIn("leftover_stacked_cream", blocked)
        ok = self.mf.entry_publish_block_reason(
            {
                "local": "assets/sg-morning-flyer-2026-11-15-pyramid-today.jpg",
                "url": "https://shopsacredground.com/wp-content/uploads/sg-morning-flyer-2026-11-15-pyramid-today.jpg",
                "founder_approved": True,
            }
        )
        self.assertIsNone(ok)

    def test_publish_can_schedule_blocks_banned_url(self):
        from unittest.mock import patch

        from marketing import publish

        draft = {
            "campaign": "today",
            "approval_status": "approved",
            "status": "approved",
            "image": {
                "url": (
                    "https://media.zernio.com/media/"
                    "x_sg-morning-flyer-2026-08-25-astrology-tarot-pride-2026-08-25.png"
                ),
                "rule": "morning_flyer",
            },
        }
        with patch("marketing.publish.control.phase", return_value=2), patch(
            "marketing.publish.control.is_paused", return_value=False
        ):
            ok, reason = publish.can_schedule(draft)
        self.assertFalse(ok)
        self.assertEqual(reason, "banned_mystic_navy_pil_image")

    def test_set_flyer_url_refuses_banned_remote(self):
        day = date(2099, 1, 1)
        data = self.mf.load_flyers_config()
        flyers = data.setdefault("flyers", {})
        flyers[day.isoformat()] = {
            "label": "test",
            "covers": [],
            "local": "",
            "url": "",
            "generation_source": "pil_compositor_preview",
        }
        self.mf.save_flyers_config(data)
        try:
            with self.assertRaises(ValueError):
                self.mf.set_flyer_url(
                    day,
                    "https://media.zernio.com/media/"
                    "x_sg-morning-flyer-2099-01-01-foo-pride-2099-01-01.png",
                )
        finally:
            data = self.mf.load_flyers_config()
            (data.get("flyers") or {}).pop(day.isoformat(), None)
            self.mf.save_flyers_config(data)

    def test_founder_locked_url_blocks_compositor_and_stale_drafts(self):
        from marketing import publish, store

        day = date(2026, 8, 26)
        locked = self.mf.founder_approved_flyer_url(day, "facebook")
        self.assertIn("1787594520", locked)
        bad = (
            "https://media.zernio.com/media/"
            "x_sg-morning-flyer-2026-08-26-tina-karen-pride-2026-08-26.png"
        )
        self.assertFalse(
            self.mf.morning_image_url_is_authorized(day, bad, platform="facebook")
        )
        self.assertTrue(
            self.mf.morning_image_url_is_authorized(day, locked, platform="facebook")
        )
        stale = {
            "campaign": "today",
            "platform": "facebook",
            "fingerprint": "today|2026-08-26|facebook|1,2",
            "status": "approved",
            "image": {"url": bad},
            "notes": ["flyer_day:2026-08-26"],
        }
        self.assertTrue(store.is_stale_morning_draft(stale, "2026-08-26"))
        ok, reason = publish.can_schedule(stale)
        self.assertFalse(ok)
        self.assertIn(
            reason,
            ("stale_morning_flyer_image", "banned_mystic_navy_pil_image"),
        )

    def test_ensure_flyer_skips_pride_bake_on_founder_locked_url(self):
        day = date(2026, 8, 26)
        entry = self.mf.flyer_entry_for_day(day)
        self.assertTrue(entry.get("founder_approved"))
        self.assertTrue(entry.get("pride_baked_in"))
        url_before = entry.get("url")
        info = self.mf.ensure_flyer_for_day(day, [], force=False)
        self.assertIn(info.get("action"), ("exists", "scheduled_skip"))
        self.assertFalse(info.get("needs_upload"))
        self.assertEqual(self.mf.flyer_entry_for_day(day).get("url"), url_before)
        self.assertNotIn("-pride-", str(info.get("local") or ""))

    def test_pil_preview_writes_under_pil_preview_dir(self):
        day = date(2099, 2, 2)
        events = [
            self.Event(
                id=1,
                title="Tarot with Adie",
                start_date="2099-02-02 12:00:00",
                end_date="2099-02-02 17:00:00",
                url="https://shopsacredground.com/adie/",
            )
        ]
        info = self.mf.ensure_flyer_for_day(
            day, events, force=True, allow_pil_preview=True
        )
        local = str(info.get("local") or "")
        self.assertIn("_pil_preview/", local.replace("\\", "/"))
        self.assertTrue(self.mf.flyer_is_banned_mystic_navy_pil(local))
        self.assertEqual(
            self.mf.select_flyer_url_for_platform(info["entry"], "facebook"),
            ("", False),
        )
        data = self.mf.load_flyers_config()
        (data.get("flyers") or {}).pop(day.isoformat(), None)
        self.mf.save_flyers_config(data)
        if local and os.path.isfile(local):
            os.remove(local)


if __name__ == "__main__":
    unittest.main()

class TestMeditationAlwaysSevenToEight(unittest.TestCase):
    """Founder Aug 31 2026: Free Community Meditation is always 7–8 CT, never 7–9."""

    def test_enrich_clamps_tec_two_hour_window(self):
        from marketing.models import Event
        from marketing.classify import enrich, format_when

        ev = Event(
            id=14767,
            title="Free Community Meditation",
            start_date="2026-09-01 19:00:00",
            end_date="2026-09-01 21:00:00",
            url="https://shopsacredground.com/event/free-community-meditation-7/",
        )
        out = enrich(ev)
        self.assertTrue(out.end_date.endswith("20:00:00"))
        when = format_when(
            Event(
                id=14767,
                title="Free Community Meditation",
                start_date="2026-09-01 19:00:00",
                end_date="2026-09-01 21:00:00",
                url="https://shopsacredground.com/event/free-community-meditation-7/",
            )
        )
        self.assertIn("7:00 PM", when)
        self.assertIn("8:00 PM", when)
        self.assertNotIn("9:00", when)
