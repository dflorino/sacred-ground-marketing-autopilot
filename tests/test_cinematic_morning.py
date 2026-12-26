from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date

from PIL import Image

from marketing.cinematic.audio import audio_status
from marketing.cinematic.cost import SpendBlocked, authorize_billable_request, spend_limits
from marketing.cinematic.engine import STAGES, engine_status
from marketing.cinematic.ffmpeg_runtime import discover_ffmpeg, probe
from marketing.cinematic.jan6 import inspect_source
from marketing.cinematic.manifest import empty_manifest, publishing_eligible
from marketing.cinematic.memory import find_repetition, init_memory
from marketing.cinematic.profiles import feed_safe_for_instagram_feed, placement_route
from marketing.cinematic.providers import MockVideoProvider, get_provider, reject_shop_url
from marketing.cinematic.readiness import january_legacy_status, readiness_report
from marketing.cinematic.render import encode_image_hold, extract_frame, verify_output
from marketing.cinematic.scoring import ScoreError, score_concept
from marketing.cinematic.typography import readability_ok, title_sequence_frame
from marketing.cinematic.validate import classify_resolution, inspect_image
from marketing.morning_flyers import flyer_entry_for_day


class CinematicMorningEngineTests(unittest.TestCase):
    def test_ffmpeg_discovers_bundled_binary(self) -> None:
        found = discover_ffmpeg()
        self.assertTrue(found.get("ok"), found)
        self.assertTrue(os.path.isfile(found["path"]))

    def test_engine_has_24_stages_and_zero_spend(self) -> None:
        self.assertEqual(len(STAGES), 24)
        status = engine_status()
        self.assertEqual(status["spend"]["billable_generation_authorized_usd"], 0)
        self.assertFalse(status["publishes"])
        self.assertTrue(status["legacy_flyer_engine_preserved"])

    def test_h264_vertical_and_feed_renders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            still = os.path.join(tmp, "still.jpg")
            Image.new("RGB", (1080, 1920), (20, 10, 30)).save(still)
            vertical = os.path.join(tmp, "v.mp4")
            encode_image_hold(still, vertical, seconds=0.4, fps=30)
            info = probe(vertical)
            self.assertEqual(info.get("width"), 1080)
            self.assertEqual(info.get("height"), 1920)
            self.assertTrue(str(info.get("video_codec") or "").startswith("h264"))
            feed_still = os.path.join(tmp, "feed.jpg")
            Image.new("RGB", (1080, 1350), (20, 10, 30)).save(feed_still)
            feed = os.path.join(tmp, "f.mp4")
            encode_image_hold(feed_still, feed, seconds=0.4, fps=30)
            feed_info = probe(feed)
            self.assertEqual((feed_info.get("width"), feed_info.get("height")), (1080, 1350))
            thumb = os.path.join(tmp, "thumb.jpg")
            extract_frame(vertical, thumb)
            self.assertTrue(os.path.isfile(thumb))

    def test_inspects_actual_jan6_source_not_requested_size(self) -> None:
        report = inspect_source()
        native = report["inspection"]
        self.assertEqual(native["width"], 768)
        self.assertEqual(native["height"], 1376)
        self.assertTrue(report["flag_for_replacement"])
        self.assertFalse(report["suitable_for_final_opening_shot"])
        classified = classify_resolution((768, 1376), (1080, 1920))
        self.assertTrue(classified["upscaled"])
        self.assertFalse(classified["represent_as_native_1080p"])

    def test_instagram_feed_gate_stays_closed_for_vertical(self) -> None:
        self.assertFalse(feed_safe_for_instagram_feed(1080, 1920))
        self.assertTrue(feed_safe_for_instagram_feed(1080, 1350))
        blocked = placement_route("vertical", "instagram_feed")
        self.assertFalse(blocked["ok"])
        allowed = placement_route("feed", "instagram_feed")
        self.assertTrue(allowed["ok"])

    def test_billable_generation_is_blocked(self) -> None:
        limits = spend_limits()
        self.assertEqual(limits["billable_generation_authorized_usd"], 0)
        with self.assertRaises(SpendBlocked):
            authorize_billable_request(
                campaign="jan6",
                shot="A",
                provider="kling_openrouter",
                model="kwaivgi/kling-v3.0-pro",
                duration_s=10,
                resolution="720p",
                estimated_cost_usd=1.10,
            )
        kling = get_provider("kling")
        with self.assertRaises(SpendBlocked):
            kling.submit({"campaign": "jan6", "shot": "A", "duration": 10})

    def test_mock_provider_and_shop_url_guard(self) -> None:
        mock = MockVideoProvider().submit({"shot": "A"})
        self.assertTrue(mock["mocked"])
        with self.assertRaises(ValueError):
            reject_shop_url("https://shopsacredground.com/wp-content/uploads/x.jpg")

    def test_rejected_lost_and_found_rename_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "memory.sqlite")
            init_memory(db)
            hit = find_repetition(
                title="The Cosmic Retrieval Department",
                visual_mechanism="lost-and-found-counter",
                environment="ordinary counter with lamps and folded blankets",
                tokens="lost found counter lamp blanket",
                db_path=db,
            )
            self.assertTrue(hit["repetitive"])
            self.assertFalse(hit["recycle_allowed"])

    def test_score_requires_justifications_and_does_not_approve_publish(self) -> None:
        scores = {k: 9 for k in [
            "originality",
            "scroll_stopping",
            "visual_sophistication",
            "motion_potential",
            "emotional_or_humorous_impact",
            "brand_relevance",
            "practitioner_relevance",
            "shareability",
            "replay_potential",
            "readability",
        ]}
        with self.assertRaises(ScoreError):
            score_concept(scores, {})
        just = {k: "Specific reason for this score." for k in scores}
        result = score_concept(scores, just)
        self.assertEqual(result["total"], 90)
        self.assertTrue(result["passes_internal_screen"])
        self.assertFalse(result["founder_approved"])
        self.assertFalse(result["publish_authorized"])

    def test_manifest_existence_is_not_approval(self) -> None:
        manifest = empty_manifest("2027-01-06")
        gate = publishing_eligible(manifest)
        self.assertFalse(gate["eligible"])
        self.assertIn("experimental_asset", gate["reasons"])

    def test_jan1_flyer_preserved_and_jan2_jan3_approval_not_manufactured(self) -> None:
        jan1 = flyer_entry_for_day(date(2027, 1, 1))
        self.assertTrue(jan1 and jan1.get("founder_approved"))
        self.assertIsNone(flyer_entry_for_day(date(2027, 1, 2)))
        self.assertIsNone(flyer_entry_for_day(date(2027, 1, 3)))
        legacy = january_legacy_status()
        self.assertFalse(legacy["2027-01-02"]["founder_approved_verified"])
        self.assertIsNone(legacy["2027-01-02"]["proposed_repair"])
        self.assertFalse(legacy["2027-01-03"]["in_morning_flyers"])

    def test_typography_and_readability(self) -> None:
        frame = title_sequence_frame(
            profile_id="vertical",
            t=2.0,
            duration=3.5,
            lines=[{"text": "YOUR FUTURE JUST BLINKED.", "size": 58, "y": 700, "appear_at": 0}],
        )
        self.assertEqual(frame.size, (1080, 1920))
        self.assertTrue(readability_ok(58, "vertical"))

    def test_silent_audio_until_library_exists(self) -> None:
        status = audio_status()
        self.assertTrue(status["silent_allowed"])
        self.assertEqual(status["approved_count"], 0)

    def test_readiness_flags_missing_january_mornings(self) -> None:
        report = readiness_report(days=7, start=date(2027, 1, 1))
        self.assertTrue(report["fail_closed_9am_preserved"])
        self.assertIn("2027-01-02", report["missing_approved_assets"])
        self.assertNotIn("2027-01-01", report["missing_approved_assets"])


if __name__ == "__main__":
    unittest.main()
