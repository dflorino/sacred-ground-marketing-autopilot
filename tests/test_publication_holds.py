from __future__ import annotations

import hashlib
import json
import os
import unittest
from datetime import date, datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from tests.test_autopilot import ROOT, AutopilotTests, _campaign_platforms

CT = ZoneInfo("America/Chicago")


class PublicationHoldTests(unittest.TestCase):
    setUp = AutopilotTests.setUp
    _add_approved_flyer = AutopilotTests._add_approved_flyer

    def _run(self, day: date):
        from marketing import pipeline

        as_of = datetime(day.year, day.month, day.day, 8, 0, tzinfo=CT)
        result = pipeline.generate_batch(source="fixture", as_of=as_of)
        self.assertTrue(result["ok"])
        return result

    def _drafts(self, result, campaign):
        return [d for d in result["drafts"] if d["campaign"] == campaign]

    def _skips(self, result, campaign):
        return {s.get("reason") for s in result["draft_skips"] if s.get("campaign") == campaign}

    def _publish(self, campaign, day):
        from marketing import publish

        with patch("marketing.ingest.today_local", return_value=day), patch.dict(
            os.environ, {"ZERNIO_API_KEY": "test"}
        ), patch("marketing.publish.create_zernio_post") as create:
            out = publish.publish_campaign_drafts(campaign=campaign)
        create.assert_not_called()
        return out

    def _can_schedule(self, campaign, day, url, notes=()):
        from marketing import publish

        draft = {
            "campaign": campaign,
            "platform": "facebook",
            "fingerprint": f"{campaign}|{day}|facebook|1",
            "status": "approved",
            "approval_status": "approved",
            "image": {"url": url},
            "notes": list(notes),
        }
        with patch("marketing.publish.control.phase", return_value=2), patch(
            "marketing.publish.control.is_paused", return_value=False
        ):
            return publish.can_schedule(draft)

    def test_tonight_recycled_night_is_held(self):
        from marketing import images

        day = date(2026, 12, 27)
        result = self._run(day)
        self.assertEqual(self._drafts(result, "week_ahead"), [])
        self.assertIn("founder_hold", self._skips(result, "week_ahead"))
        self.assertIsNone(images.plan_image([], "week_ahead", day=day).url)
        self.assertEqual(
            self._can_schedule("week_ahead", "2026-12-27", "https://example.com/n.jpg"),
            (False, "founder_hold"),
        )
        out = self._publish("week_ahead", day)
        self.assertEqual((out["action"], out["reason"]), ("skipped", "founder_hold"))

    def test_december_mornings_still_draft(self):
        for d in range(27, 32):
            day = date(2026, 12, d)
            result = self._run(day)
            today = self._drafts(result, "today")
            self.assertEqual({x["platform"] for x in today}, _campaign_platforms("today"), day)

    def test_january_mornings_are_not_generated_or_drafted(self):
        from marketing import images, morning_flyers as mf

        before = set(mf.load_flyers_config()["flyers"])
        scheduled = {4, 5, 8, 9, 10, 12, 24, 30}
        for d in range(2, 32):
            day = date(2027, 1, d)
            for force in (False, True):
                info = mf.ensure_flyer_for_day(day, [], force=force, allow_pil_preview=True)
                self.assertEqual(info["action"], "scheduled_skip")
                self.assertEqual(info["reason"], "automatic_generation_disabled")
                self.assertFalse(info["needs_ai_generation"])
            if d in scheduled:
                continue
            plan = images.plan_image([], "today", day=day)
            self.assertIsNone(plan.url)
            self.assertEqual(plan.rule, "publishing_authorization_required")
        self.assertEqual(set(mf.load_flyers_config()["flyers"]), before)

        for d in (2, 3, 6, 7, 11, 31):
            day = date(2027, 1, d)
            result = self._run(day)
            self.assertEqual(self._drafts(result, "today"), [])
            self.assertIn("publishing_authorization_required", self._skips(result, "today"))
            out = self._publish("today", day)
            self.assertEqual(out["reason"], "publishing_authorization_required")

    def test_creative_lock_is_not_publishing_authorization(self):
        from marketing import images, morning_flyers as mf

        day = date(2027, 1, 24)
        self._add_approved_flyer("2027-01-24")
        url = mf.flyer_entry_for_day(day)["url"]
        self.assertFalse(mf.today_auto_publish_allowed(day))
        self.assertIsNone(images.plan_image([], "today", day=day).url)
        self.assertEqual(
            self._can_schedule("today", "2027-01-24", url, ["flyer_day:2027-01-24"]),
            (False, "publishing_authorization_required"),
        )
        # A January 1 post that would carry the January 2 plate is held too.
        self.assertEqual(
            self._can_schedule("today", "2027-01-01", url, ["flyer_day:2027-01-02"]),
            (False, "publishing_authorization_required"),
        )

        data = mf.load_flyers_config()
        data["flyers"]["2027-01-24"]["publishing_authorized"] = True
        mf.save_flyers_config(data)
        images.morning_flyers.cache_clear()
        self.assertTrue(mf.today_auto_publish_allowed(day))
        self.assertEqual(images.plan_image([], "today", day=day).url, url)

    def test_january_first_fireworks_stay_authorized(self):
        from marketing import morning_flyers as mf
        from marketing.publication_holds import publication_hold

        day = date(2027, 1, 1)
        self.assertIsNone(publication_hold("today", day))
        self.assertTrue(mf.today_auto_publish_allowed(day))
        info = mf.ensure_flyer_for_day(day, [], force=True)
        self.assertEqual(info["reason"], "automatic_generation_disabled")
        self.assertIn("fireworks", info["url"])

    def test_blocked_flyer_reports_its_real_reason(self):
        from marketing import images, morning_flyers as mf

        data = mf.load_flyers_config()
        data["flyers"]["2026-07-09"] = {
            "url": "https://example.com/held.jpg",
            "awaiting_founder_review": True,
        }
        mf.save_flyers_config(data)
        images.morning_flyers.cache_clear()
        plan = images.plan_image([], "today", day=date(2026, 7, 9))
        self.assertEqual((plan.rule, plan.recommendation), ("morning_flyer_blocked", "awaiting_founder_review"))
        result = self._run(date(2026, 7, 9))
        self.assertIn("morning_flyer_blocked", self._skips(result, "today"))

    def test_retired_night_plate_is_held(self):
        day = date(2026, 12, 6)
        result = self._run(day)
        self.assertEqual(self._drafts(result, "week_ahead"), [])
        self.assertIn("retired_date_plate", self._skips(result, "week_ahead"))
        self.assertEqual(self._publish("week_ahead", day)["reason"], "retired_date_plate")

    def test_approved_meditation_plates_rotate_once_each(self):
        from marketing import images, store

        cfg = images.meditation_plates_config()
        plates = cfg["plates"]
        days = sorted(plates)
        self.assertEqual(days, ["2026-12-29", "2027-01-05", "2027-01-12", "2027-01-19"])
        self.assertEqual(len({p["url"] for p in plates.values()}), 4)
        for key in days:
            day = date.fromisoformat(key)
            self.assertEqual(day.weekday(), 1)
            plate = plates[key]
            for rel in (plate["local"], plate["source"]):
                with open(os.path.join(ROOT, rel), "rb") as fh:
                    self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), plate["sha256"])
            result = self._run(day)
            tm = self._drafts(result, "tuesday_meditation")
            self.assertEqual({d["platform"] for d in tm}, _campaign_platforms("tuesday_meditation"))
            for d in tm:
                draft = store.get_draft(d["id"])
                self.assertEqual(draft["image"]["url"], plate["url"])
                self.assertTrue(images.skip_brand_overlays(draft["image"]))
                self.assertTrue(draft["schedule_recommendation"]["recommended_at"].startswith(f"{key}T16:00:00"))
            self.assertEqual(self._can_schedule("tuesday_meditation", key, plate["url"]), (True, "ok"))
            self.assertEqual(
                self._can_schedule("tuesday_meditation", key, "https://example.com/old.png"),
                (False, "stale_meditation_image"),
            )

        after = date.fromisoformat(days[-1]) + timedelta(days=7)
        result = self._run(after)
        self.assertEqual(self._drafts(result, "tuesday_meditation"), [])
        self.assertIn("meditation_plate_missing", self._skips(result, "tuesday_meditation"))
        self.assertEqual(self._publish("tuesday_meditation", after)["reason"], "meditation_plate_missing")

    def test_2027_night_schedule_is_not_active(self):
        from marketing.atmosphere import atmosphere_config

        path = os.path.join(ROOT, "config", "night_schedule_2027_proposed.json")
        with open(path, encoding="utf-8") as fh:
            proposed = json.load(fh)
        self.assertFalse(proposed["active"])
        live = (atmosphere_config().get("nighttime") or {}).get("date_plates") or {}
        self.assertFalse([k for k in live if k.startswith("2027-")])
        files = [row["local"] for row in proposed["schedule"]]
        self.assertFalse([f for f in files if "n-dec31-nye" in f])
        self.assertEqual(len(files), len(set(files)))
        publish_days = [row["publish_date"] for row in proposed["schedule"]]
        self.assertEqual(len(publish_days), len(set(publish_days)))
        for f in files:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, f)), f)

    def test_locked_loops_cannot_be_rebuilt(self):
        from marketing.cinematic.campaign_files import refuse_locked_rebuild

        for day in ("2027-01-08", "2027-01-09", "2027-01-24", "2027-01-30"):
            with self.assertRaises(SystemExit):
                refuse_locked_rebuild(day)
        try:
            import numpy  # noqa: F401
        except ImportError:
            return
        from marketing.cinematic import jan8_mirror_loop, jan24_bird_loop, jan30_window_loop

        for module, builder in (
            (jan8_mirror_loop, "build_mirror_loop"),
            (jan24_bird_loop, "build_bird_loop"),
            (jan30_window_loop, "build_window_loop"),
        ):
            with patch.object(module, "SRC", os.path.join(self._tmpdir, "missing.mp4")):
                with self.assertRaises(SystemExit):
                    getattr(module, builder)()


del AutopilotTests

if __name__ == "__main__":
    unittest.main()
