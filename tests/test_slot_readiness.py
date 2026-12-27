from __future__ import annotations

import unittest
from datetime import date

from marketing import slot_readiness


class SlotReadinessTests(unittest.TestCase):
    def test_libra_sep22_fails_closed(self) -> None:
        block = slot_readiness.afternoon_block(date(2026, 9, 22))
        self.assertIsNotNone(block)
        self.assertEqual(block["reason"], "required_plate_missing")
        self.assertIn("Libra", str(block.get("theme") or "") + str(block.get("detail") or ""))

    def test_peace_sep21_has_plate(self) -> None:
        self.assertIsNone(slot_readiness.afternoon_block(date(2026, 9, 21)))

    def test_optional_sep10_does_not_block(self) -> None:
        self.assertIsNone(slot_readiness.afternoon_block(date(2026, 9, 10)))

    def test_thursday_clip_owns_slot(self) -> None:
        block = slot_readiness.afternoon_block(date(2026, 9, 24))
        self.assertIsNotNone(block)
        self.assertEqual(block["reason"], "cinematic_short_owns_slot")

    def test_ordinary_day_still_posts(self) -> None:
        self.assertIsNone(slot_readiness.afternoon_block(date(2026, 9, 23)))

    def test_scorpio_season_covered_by_witches_night_plate(self) -> None:
        """Oct 23 Scorpio is inside the Witches Night 5pm window — plate ready."""
        self.assertIsNone(slot_readiness.afternoon_block(date(2026, 10, 23)))

    def test_sagittarius_season_has_plate(self) -> None:
        """Nov 22 Sagittarius is on the 5pm BF sale plate (season in cream)."""
        self.assertIsNone(slot_readiness.afternoon_block(date(2026, 11, 22)))

    def test_thanksgiving_cinematic_owns_5pm(self) -> None:
        block = slot_readiness.afternoon_block(date(2026, 11, 26))
        self.assertIsNotNone(block)
        self.assertEqual(block["reason"], "cinematic_short_owns_slot")

    def test_check_range_reports_libra(self) -> None:
        report = slot_readiness.check_range(days=1, start=date(2026, 9, 22))
        self.assertFalse(report["ok"])
        self.assertEqual(report["missing"], 1)

    def test_cli_exits_1_when_missing(self) -> None:
        from marketing.__main__ import main

        self.assertEqual(
            main(["check-slot-readiness", "--start", "2026-09-22", "--days", "1"]),
            1,
        )
        self.assertEqual(
            main(["check-slot-readiness", "--start", "2026-09-23", "--days", "1"]),
            0,
        )


class JanuaryFlyerRotationTests(unittest.TestCase):
    """Dec 26 2026: the old 5pm flyers posted because the new set was never pushed."""

    def test_january_rotation_uses_only_the_larger_type_flyers(self) -> None:
        import os
        from datetime import timedelta

        from marketing import captions, images, schedule

        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        base = "https://shopsacredground.com/wp-content/uploads/sg-afternoon-spotlight-2027-01-"
        expected = [
            base + "special-events-room-v2.jpg",
            base + "regular-classes-room.jpg",
            base + "practitioners-adie-lisa-v2.jpg",
            base + "practitioners-lita-tina-v2.jpg",
        ]
        images.afternoon_spotlight_plates.cache_clear()
        day = date(2026, 12, 27)
        index = 0
        while day <= date(2027, 1, 31):
            if not images.skip_afternoon_publish(day) and not schedule.should_run_tuesday_meditation(day):
                plan = images.plan_image([], "afternoon_spotlight", day=day, platform="facebook")
                self.assertEqual(plan.url, expected[index % 4], f"wrong 5pm flyer on {day}")
                self.assertTrue(plan.prebranded)
                plate = images._afternoon_plate_for_day(day)
                self.assertTrue(os.path.isfile(os.path.join(root, plate["local"])))
                text = captions.caption_afternoon_spotlight(None, "facebook", day)["text"]
                self.assertIn(plate["caption_opener"], text)
                self.assertNotIn("Moon Alchemy", text)
                index += 1
            day += timedelta(days=1)
        self.assertGreater(index, 25)
