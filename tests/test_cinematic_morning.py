from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date, datetime
from zoneinfo import ZoneInfo

from PIL import Image

from marketing.cinematic.audio import audio_status
from marketing.cinematic.cost import (
    SpendBlocked,
    authorize_billable_request,
    monthly_spent_usd,
    preview_billable_request,
    remaining_monthly_usd,
    spend_limits,
)
from marketing.cinematic.library import rejected_ids, search_library
from marketing.cinematic.engine import STAGES, engine_status
from marketing.cinematic.models import (
    comparison_status,
    month_day_count,
    proposed_allocation_cost,
    recommend_model,
)
from marketing.cinematic.ffmpeg_runtime import discover_ffmpeg, probe
from marketing.cinematic.jan6 import inspect_source
from marketing.cinematic.manifest import empty_manifest, publishing_eligible
from marketing.cinematic.memory import find_repetition, init_memory
from marketing.cinematic.profiles import feed_safe_for_instagram_feed, placement_route
from marketing.cinematic.cost import campaign_authorization
from marketing.cinematic.preproduction import preproduction_ready
from marketing.cinematic.providers import MockVideoProvider, get_provider, reject_shop_url
from marketing.cinematic.readiness import january_legacy_status, readiness_report
from marketing.cinematic.render import encode_image_hold, extract_frame, verify_output
from marketing.cinematic.continuity import jan6_v3_continuity, review_continuity
from marketing.cinematic.preproduction import preproduction_ready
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
        self.assertEqual(status["spend"]["max_monthly_expenditure_usd"], 50)
        self.assertEqual(status["spend"]["max_daily_expenditure_usd"], 0)
        self.assertFalse(status["spend"]["topview_allowed"])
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
        veo = get_provider("veo")
        with self.assertRaises(SpendBlocked):
            veo.submit({"campaign": "jan6", "shot": "A", "duration": 4})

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
        paid = score_concept(scores, just, paid=True)
        self.assertEqual(paid["threshold"], 95)
        self.assertFalse(paid["passes_internal_screen"])
        high = {k: 10 for k in scores}
        high_just = {k: "Specific reason for this score." for k in high}
        blocked = score_concept(high, high_just, paid=True)
        self.assertEqual(blocked["total"], 100)
        self.assertFalse(blocked["passes_internal_screen"])
        self.assertIn("character_continuity", blocked["failed_mandatory"])
        ready = score_concept(
            high,
            high_just,
            paid=True,
            mandatory={
                "character_continuity": True,
                "visual_integrity": True,
                "accurate_business_information": True,
                "professional_execution": True,
            },
        )
        self.assertTrue(ready["passes_internal_screen"])
        self.assertFalse(ready["founder_approved"])
        self.assertFalse(ready["publish_authorized"])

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

    def test_monthly_cap_tracks_december_expense_not_january_publish_date(self) -> None:
        limits = spend_limits()
        self.assertEqual(limits["max_monthly_expenditure_usd"], 50)
        self.assertEqual(limits["max_cost_per_campaign_usd"], 10)
        from marketing.cinematic.profiles import engine_config
        cfg = engine_config()
        self.assertEqual(cfg.get("first_full_evaluation_month"), "2027-01")
        self.assertTrue(cfg.get("campaign_approval_covers_in_scope_steps"))
        self.assertTrue(cfg.get("publication_requires_founder_approval"))
        self.assertIsNone(cfg.get("exclusive_video_model"))
        self.assertTrue(cfg.get("model_aware_selection"))
        status = comparison_status()
        self.assertIsNone(status["exclusive_video_model"])
        self.assertFalse(status["permanent_allocation_locked"])
        self.assertTrue(status["comparison_authorized"])
        self.assertEqual(status["comparison_max_combined_usd"], 8.25)
        self.assertEqual(month_day_count(2027, 1), 31)
        self.assertEqual(month_day_count(2027, 2), 28)
        rec = recommend_model("human_character_continuity")
        self.assertTrue(rec["ok"])
        self.assertEqual(rec["reason"], "preferred_premium_after_founder_review")
        self.assertEqual(rec["model"], "x-ai/grok-imagine-video-1.5")
        self.assertFalse(rec["exclusive"])
        self.assertEqual(status["preferred_video_model"], "x-ai/grok-imagine-video-1.5")
        cost = proposed_allocation_cost()
        self.assertTrue(cost["fits_ceiling"])
        self.assertAlmostEqual(cost["subtotal_usd"], 40.23, places=2)
        self.assertAlmostEqual(cost["revision_reserve_usd"], 9.77, places=2)
        camp = campaign_authorization("cinematic-model-comparison-2026-12")
        self.assertEqual(camp["kind"], "model_comparison")
        self.assertTrue(camp["founder_spend_approved"])
        self.assertEqual(camp["authorized_usd"], 8.25)
        packet = preproduction_ready("cinematic-model-comparison-2026-12")
        self.assertTrue(packet["ready"])
        preview = preview_billable_request(
            campaign="cinematic-model-comparison-2026-12",
            shot="CMP-A",
            provider="grok_imagine_1_5",
            model="x-ai/grok-imagine-video-1.5",
            duration_s=6,
            resolution="1080p",
            estimated_cost_usd=1.51,
        )
        self.assertFalse(preview["authorized"])
        self.assertLessEqual(preview["authorized_total_usd"], 8.25)
        over = preview_billable_request(
            campaign="cinematic-model-comparison-2026-12",
            shot="CMP-A-retry",
            provider="grok_imagine_1_5",
            model="x-ai/grok-imagine-video-1.5",
            duration_s=6,
            resolution="1080p",
            estimated_cost_usd=8.26,
        )
        self.assertFalse(over["authorized"])
        grok = get_provider("x-ai/grok-imagine-video-1.5")
        lite = get_provider("grok_lite")
        veo_lite = get_provider("veo_lite")
        self.assertEqual(grok.model, "x-ai/grok-imagine-video-1.5")
        self.assertEqual(lite.model, "x-ai/grok-imagine-video-1.5-lite")
        self.assertEqual(veo_lite.model, "google/veo-3.1-lite")
        self.assertEqual(grok.estimate(6), 1.51)
        self.assertEqual(lite.estimate(6), 0.85)
        self.assertEqual(veo_lite.estimate(6, with_image=False), 0.30)
        with self.assertRaises(ValueError):
            lite.build_payload({"duration": 6, "last_frame_path": "missing.jpg", "prompt": "x"})
        with self.assertRaises(SpendBlocked):
            grok.submit({"campaign": "jan6", "shot": "CMP-A", "duration": 6})
        self.assertEqual(limits["max_daily_expenditure_usd"], 0)
        self.assertEqual(limits["january_6_experimental_cap_usd"], 8)
        self.assertFalse(limits["carry_unused_monthly_funds"])
        self.assertTrue(limits["expense_month_follows_incurred_date"])
        when = datetime(2026, 12, 26, 13, 0, tzinfo=ZoneInfo("America/Chicago"))
        january = datetime(2027, 1, 6, 9, 0, tzinfo=ZoneInfo("America/Chicago"))
        if os.path.isfile(os.path.join("data", "cinematic", "spend-ledger.json")):
            self.assertAlmostEqual(monthly_spent_usd(when), 14.78, places=2)
            self.assertAlmostEqual(remaining_monthly_usd(when), 35.22, places=2)
            self.assertAlmostEqual(monthly_spent_usd(january), 0.0, places=2)
            self.assertAlmostEqual(remaining_monthly_usd(january), 50.0, places=2)
        blocked = preview_billable_request(
            campaign="2027-01-06",
            shot="X",
            provider="veo",
            model="google/veo-3.1",
            duration_s=4,
            resolution="1080p",
            estimated_cost_usd=0.8,
        )
        self.assertFalse(blocked["authorized"])
        self.assertEqual(blocked["reason"], "further_generation_not_authorized")
        self.assertLessEqual(blocked["authorized_total_usd"], 10)
        self.assertEqual(blocked["monthly_cap_usd"], 50)
        over = preview_billable_request(
            campaign="jan6",
            shot="A",
            provider="veo",
            model="google/veo-3.1",
            duration_s=4,
            resolution="1080p",
            estimated_cost_usd=6.0,
        )
        self.assertFalse(over["authorized"])

    def test_library_search_does_not_promote_rejected_shots(self) -> None:
        rejected = rejected_ids()
        self.assertIn("jan6-shot-c-rejected", rejected)
        hits = search_library(query="dimensional-tarot")
        ids = {item.get("asset_id") for item in hits}
        self.assertIn("jan6-shot-c-lastframe", ids)
        self.assertNotIn("jan6-shot-c-rejected", ids)
        rejected_hits = search_library(query="dimensional-tarot", include_rejected=True)
        rejected_found = {item.get("asset_id") for item in rejected_hits}
        self.assertIn("jan6-shot-c-rejected", rejected_found)

    def test_paid_generation_requires_finished_preproduction_packet(self) -> None:
        packet = preproduction_ready("2027-01-06")
        self.assertTrue(packet["ready"])
        incomplete = preproduction_ready("2027-01-06", {})
        self.assertFalse(incomplete["ready"])
        self.assertEqual(incomplete["reason"], "paid_preproduction_incomplete")
        finished = preproduction_ready(
            "2027-01-06",
            {
                "creative_concept": "One visual event.",
                "storyboard": "Open, reveal, hold.",
                "character_references": "Locked face.",
                "visual_continuity": "Same woman throughout.",
                "motion_instructions": "Slow push, then hold.",
                "typography_treatment": "Type emerges from the picture.",
                "sound_direction": "Original restrained effects.",
                "character_continuity": True,
                "visual_integrity": True,
                "accurate_business_information": True,
                "professional_execution": True,
                "paid_creative_score": 95,
            },
        )
        self.assertTrue(finished["ready"])
        preview = preview_billable_request(
            campaign="2027-01-06",
            shot="X",
            provider="veo",
            model="google/veo-3.1",
            duration_s=4,
            resolution="1080p",
            estimated_cost_usd=0.8,
        )
        self.assertFalse(preview["authorized"])
        self.assertEqual(preview["reason"], "further_generation_not_authorized")

    def test_two_january_6_faces_fail_character_continuity(self) -> None:
        mixed = review_continuity(
            [
                {"asset_id": "jan6-shot-a", "character_identity": "jan6-woman-closed-eye"},
                {"asset_id": "jan6-shot-b", "character_identity": "jan6-galaxy-eye-woman"},
            ],
            master_character_id="jan6-galaxy-eye-woman",
        )
        self.assertFalse(mixed["ok"])
        self.assertIn("multiple_character_identities", mixed["failures"])
        self.assertTrue(jan6_v3_continuity()["ok"])

    def test_january_6_rejected_sound_is_not_promoted(self) -> None:
        rejected = rejected_ids()
        self.assertIn("jan6-v2-sfx", rejected)
        self.assertIn("jan6-v3-atmosphere", rejected)
        self.assertIn("jan6-v3-vertical-sound", rejected)
        hits = search_library(query="assembled-commercial-v3")
        ids = {item.get("asset_id") for item in hits}
        self.assertIn("jan6-v3-vertical-silent", ids)
        self.assertNotIn("jan6-v3-vertical-sound", ids)
        self.assertNotIn("jan6-v3-atmosphere", ids)

    def test_january_6_galaxy_eye_is_watched_not_a_daily_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "memory.sqlite")
            init_memory(db)
            hit = find_repetition(
                title="Another galaxy in an eye",
                visual_mechanism="galaxy",
                environment="human eye close-up",
                tokens="galaxy iris glowing eyes",
                db_path=db,
            )
            self.assertTrue(hit["watch"])
            self.assertTrue(hit["recycle_allowed"])


if __name__ == "__main__":
    unittest.main()
