from __future__ import annotations

import copy
import io
import json
import os
import subprocess
import unittest
from datetime import date, datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from tests.test_autopilot import ROOT, AutopilotTests, _campaign_platforms

CT = ZoneInfo("America/Chicago")
SCHEDULED = ("2027-01-04", "2027-01-05", "2027-01-08", "2027-01-09", "2027-01-10", "2027-01-12", "2027-01-24", "2027-01-30")


class CinematicPublishTests(unittest.TestCase):
    setUp = AutopilotTests.setUp

    def _entry(self, day):
        return self._mf.flyer_entry_for_day(date.fromisoformat(day))

    def _events(self, day):
        from marketing.models import Event

        return [
            Event(id=e["id"], title=f"Session {e['id']}", start_date=e["start"], end_date=e["end"],
                  url="https://shopsacredground.com/events/")
            for e in self._entry(day)["cinematic"]["expected_events"]
        ]

    def _run(self, day, events):
        from marketing import pipeline

        d = date.fromisoformat(day)
        with patch("marketing.pipeline.load_events", return_value=(events, "live")):
            result = pipeline.generate_batch(
                source="live-strict", as_of=datetime(d.year, d.month, d.day, 8, 0, tzinfo=CT)
            )
        self.assertTrue(result["ok"])
        return result

    def _today(self, result):
        from marketing import store

        return [store.get_draft(d["id"]) for d in result["drafts"] if d["campaign"] == "today"]

    def _can(self, draft):
        from marketing import publish

        with patch("marketing.publish.control.phase", return_value=2), patch(
            "marketing.publish.control.is_paused", return_value=False
        ), patch.object(self._mf, "image_url_is_banned_mystic_navy_pil", return_value=False):
            return publish.can_schedule(draft)

    def test_only_authorized_mornings_are_scheduled(self):
        flyers = self._mf.load_flyers_config()["flyers"]
        authorized = sorted(k for k, v in flyers.items() if v.get("publishing_authorized") is True)
        self.assertEqual(authorized, list(SCHEDULED))

    def test_each_morning_routes_and_publishes_at_nine(self):
        from marketing import cinematic_publish as cp, publish

        for day in SCHEDULED:
            entry = self._entry(day)
            drafts = self._today(self._run(day, self._events(day)))
            self.assertEqual({d["platform"] for d in drafts}, _campaign_platforms("today"), day)
            for draft in drafts:
                profile = cp.ROUTES[draft["platform"]]
                url = entry["cinematic"]["assets"][profile]["url"]
                self.assertEqual(draft["image"]["url"], url)
                self.assertTrue(draft["schedule_recommendation"]["recommended_at"].startswith(f"{day}T09:00:00"))
                self.assertEqual(self._can(draft), (True, "ok"))
                payload = publish.schedule_payload(draft)
                self.assertEqual(payload["mediaItems"], [{"url": url, "type": "video"}])
                if draft["platform"] == "tiktok":
                    self.assertEqual(payload["tiktokSettings"]["media_type"], "video")
                    self.assertEqual(payload["content"], draft["caption"]["text"])

    def test_wrong_format_or_unverified_calendar_is_refused(self):
        day = "2027-01-09"
        assets = self._entry(day)["cinematic"]["assets"]
        draft = next(d for d in self._today(self._run(day, self._events(day))) if d["platform"] == "instagram")
        wrong = copy.deepcopy(draft)
        wrong["image"]["url"] = assets["feed"]["url"]
        self.assertEqual(self._can(wrong), (False, "cinematic_wrong_platform_asset"))
        unverified = copy.deepcopy(draft)
        unverified["notes"] = [n for n in unverified["notes"] if not n.startswith("cinematic_calendar_verified")]
        self.assertEqual(self._can(unverified), (False, "cinematic_calendar_unverified"))

    def test_changed_calendar_holds_the_morning(self):
        day = "2027-01-08"
        events = self._events(day)
        events[0].start_date = f"{day} 15:00:00"
        result = self._run(day, events)
        self.assertEqual(self._today(result), [])
        self.assertIn("cinematic_calendar_changed", {s.get("reason") for s in result["draft_skips"]})
        result = self._run(day, self._events(day)[:1])
        self.assertEqual(self._today(result), [])

    def test_film_never_runs_on_another_day(self):
        from marketing import cinematic_publish as cp

        hold = cp.planning_hold(date(2027, 1, 3), date(2027, 1, 4), self._events("2027-01-04"))
        self.assertEqual(hold["reason"], "cinematic_wrong_day")
        hold = cp.planning_hold(date(2027, 1, 4), date(2027, 1, 5), [])
        self.assertEqual(hold["reason"], "cinematic_wrong_day")
        self.assertIsNone(cp.planning_hold(date(2026, 12, 28), date(2026, 12, 28), []))

    def test_changed_or_revoked_asset_is_blocked(self):
        from marketing import cinematic_publish as cp
        from marketing.cinematic import manifest

        entry = copy.deepcopy(self._entry("2027-01-05"))
        entry["cinematic"]["assets"]["vertical"]["sha256"] = "0" * 64
        self.assertEqual(cp.block_reason(entry), "cinematic_vertical_hash_mismatch")
        entry = copy.deepcopy(self._entry("2027-01-05"))
        del entry["cinematic"]["assets"]["feed"]
        self.assertEqual(cp.block_reason(entry), "cinematic_feed_missing")
        record = manifest.load_manifest("2027-01-05")
        for change in ({"publishing_authorized": False}, {"experimental": True}, {"founder_approved": False}):
            with patch.object(manifest, "load_manifest", return_value={**record, **change}):
                self.assertTrue(cp.block_reason(self._entry("2027-01-05")))
                self.assertEqual(self._mf.founder_approved_flyer_url(date(2027, 1, 5)), "")

    def test_verified_hashes_cover_scheduled_videos(self):
        from marketing import video_safety as vs

        verified = vs._verified()
        for day in SCHEDULED:
            for asset in self._entry(day)["cinematic"]["assets"].values():
                self.assertIn(asset["sha256"], verified)
        self.assertIn("e5c39113f82f5f3396c6466b2fe4611d8b6375078fc78c12bb327cd5f782f838", verified)


class VideoSafetyTests(unittest.TestCase):
    setUp = AutopilotTests.setUp

    def _video(self, color, name):
        from marketing import video_safety as vs

        exe = vs._decoder()
        if not exe:
            self.skipTest("no video decoder")
        path = os.path.join(self._tmpdir, name)
        subprocess.run([exe, "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c={color}:s=1080x1080:d=1",
                        "-pix_fmt", "yuv420p", path], check=True)
        return path

    def test_frames_go_through_the_same_detector(self):
        from marketing import video_safety as vs

        vs._RESULTS.clear()
        banned = self._video("0x1C3460", "banned.mp4")
        fine = self._video("0xE0A020", "fine.mp4")
        self.assertTrue(self._mf.flyer_is_banned_mystic_navy_pil(banned))
        self.assertFalse(self._mf.flyer_is_banned_mystic_navy_pil(fine))

    def test_without_decoder_only_verified_bytes_pass(self):
        from marketing import video_safety as vs

        path = os.path.join(self._tmpdir, "clip.mp4")
        with open(path, "wb") as fh:
            fh.write(b"\x00\x00\x00\x18ftypisom" + b"0" * 64)
        registry = os.path.join(self._tmpdir, "verified.json")
        with open(registry, "w") as fh:
            json.dump({"videos": {}}, fh)
        vs._RESULTS.clear()
        with patch.object(vs, "_decoder", return_value=None), patch.object(vs, "VERIFIED_PATH", registry):
            with self.assertRaises(vs.VideoCheckFailed):
                self._mf.flyer_is_banned_mystic_navy_pil(path)
            with open(registry, "w") as fh:
                json.dump({"videos": {vs.file_sha256(path): {"check_version": vs.CHECK_VERSION, "banned": False}}}, fh)
            self.assertFalse(self._mf.flyer_is_banned_mystic_navy_pil(path))
        vs._RESULTS.clear()

    def test_unreadable_video_fails_closed(self):
        from marketing import publish, store

        url = "https://example.com/missing.mp4"
        draft = {"campaign": "today", "platform": "facebook", "fingerprint": "today|2026-12-28|facebook|1",
                 "status": "approved", "approval_status": "approved", "image": {"url": url}, "notes": []}
        with patch("urllib.request.urlopen", side_effect=OSError("down")), patch(
            "marketing.publish.control.phase", return_value=2
        ), patch("marketing.publish.control.is_paused", return_value=False):
            self.assertEqual(publish.can_schedule(draft), (False, "video_safety_check_failed"))
            self.assertFalse(store.is_stale_morning_draft(draft, "2026-12-28"))
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"<html>nope</html>")), patch(
            "marketing.publish.control.phase", return_value=2
        ), patch("marketing.publish.control.is_paused", return_value=False):
            self.assertEqual(publish.can_schedule(draft), (False, "video_safety_check_failed"))

    def test_fireworks_video_passes(self):
        path = os.path.join(ROOT, "assets/sg-morning-flyer-2027-01-01-newyear-closed.mp4")
        if not os.path.isfile(path):
            self.skipTest("fireworks file not present")
        self.assertFalse(self._mf.flyer_is_banned_mystic_navy_pil(path))

    def test_fireworks_url_uses_locked_local_file_when_wordpress_forbids_download(self):
        from marketing import publish

        url = "https://shopsacredground.com/wp-content/uploads/sg-holiday-fireworks-2027-01-01-1.mp4"
        path = os.path.join(ROOT, "assets/sg-morning-flyer-2027-01-01-newyear-closed.mp4")
        if not os.path.isfile(path):
            self.skipTest("fireworks file not present")
        with patch("urllib.request.urlopen", side_effect=OSError("forbidden")):
            self.assertFalse(self._mf.image_url_looks_like_banned_compositor_upload(url))
            draft = {
                "campaign": "today",
                "platform": "facebook",
                "fingerprint": "today|2027-01-01|facebook|30297",
                "status": "approved",
                "approval_status": "approved",
                "image": {"url": url, "rule": "morning_flyer"},
                "notes": ["flyer_day:2027-01-01"],
            }
            with patch("marketing.publish.control.phase", return_value=2), patch(
                "marketing.publish.control.is_paused", return_value=False
            ):
                self.assertEqual(publish.can_schedule(draft), (True, "ok"))


del AutopilotTests

if __name__ == "__main__":
    unittest.main()
