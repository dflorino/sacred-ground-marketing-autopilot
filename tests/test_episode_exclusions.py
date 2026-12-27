"""S1E12 stays out of publication, restoration, and episode feeds."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from marketing import images, publish
from marketing.episode_exclusions import (
    EXCLUDED_REASON,
    REELS_MEDIA_PATH,
    is_excluded_episode,
    is_excluded_file,
    publishable_episodes,
)

S1E12_URL = "https://shopsacredground.com/wp-content/uploads/s01e12-gen106-kobi-try.mp4"


def draft(url: str = "https://shopsacredground.com/wp-content/uploads/s01e13.mp4", text: str = "S1E13"):
    return {
        "id": "d1",
        "fingerprint": "reel|2027-01-01",
        "campaign": "reel",
        "platform": "facebook",
        "approval_status": "approved",
        "status": "approved",
        "image": {"url": url},
        "caption": {"text": text},
    }


class EpisodeExclusionTests(unittest.TestCase):
    def test_file_tokens(self):
        for value in (S1E12_URL, "S1E12.mp4", "s1e12-poster.jpg", "a-1790087734.jpg", "S01E12"):
            self.assertTrue(is_excluded_file(value), value)
        for value in ("s01e11.mp4", "s01e13.mp4", "s1e120.mp4", "s2e12.mp4", ""):
            self.assertFalse(is_excluded_file(value), value)

    def test_feed_omits_s1e12(self):
        data = json.loads(REELS_MEDIA_PATH.read_text(encoding="utf-8"))
        feed = publishable_episodes(data)
        self.assertNotIn("s1e12", feed)
        self.assertIn("s1e11", feed)
        self.assertIn("s1e13", feed)
        self.assertEqual(len(feed), len(data["episodes"]) - 1)

    def test_exclusion_survives_config_edits(self):
        edited = {"episodes": {"s1e12": {"schedule_status": "KEEP"}, "copy": {"media_id": 28556}}}
        self.assertEqual(publishable_episodes(edited), {})
        self.assertTrue(is_excluded_episode("other", {"season": 1, "episode": 12}))

    def test_publish_path_blocks_s1e12(self):
        for bad in (draft(url=S1E12_URL), draft(text="Everybody Act Normal"), draft(text="Season 1 Episode 12")):
            self.assertEqual(publish.can_schedule(bad), (False, EXCLUDED_REASON))
            with self.assertRaisesRegex(ValueError, EXCLUDED_REASON):
                publish.schedule_payload(bad)
        with patch("marketing.publish._http_json") as http:
            with self.assertRaisesRegex(ValueError, EXCLUDED_REASON):
                publish.create_zernio_post({"content": "x", "mediaItems": [{"url": S1E12_URL}]})
            http.assert_not_called()

    def test_other_episodes_still_publish(self):
        with patch("marketing.publish.control.phase", return_value=2), patch(
            "marketing.publish.control.is_paused", return_value=False
        ):
            self.assertEqual(publish.can_schedule(draft()), (True, "ok"))
        with patch("marketing.publish._http_json", return_value={"ok": True}) as http:
            publish.create_zernio_post({"content": "S1E13", "mediaItems": [{"url": "https://x/s01e13.mp4"}]})
            http.assert_called_once()

    def test_image_selection_blocks_s1e12(self):
        self.assertTrue(images.is_banned_social_image_url(S1E12_URL))
        self.assertFalse(images.is_banned_social_image_url("https://x/s01e13.jpg"))


if __name__ == "__main__":
    unittest.main()
