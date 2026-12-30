"""Offline regression tests for SSRF protection in link parsers."""

import unittest
from unittest.mock import MagicMock, patch

from wanyi_watermark.douyin_processor import DouyinProcessor
from wanyi_watermark.generic_extractor import extract_generic_media
from wanyi_watermark.xiaohongshu_processor import XiaohongshuProcessor


class SsrfProtectionTests(unittest.TestCase):
    @patch("wanyi_watermark.media_fetch.requests.get")
    def test_generic_extractor_blocks_metadata_ip(self, mock_get):
        with self.assertRaisesRegex(ValueError, "不被允许"):
            extract_generic_media("http://169.254.169.254/latest/meta-data/")
        mock_get.assert_not_called()

    @patch("wanyi_watermark.media_fetch.requests.get")
    def test_generic_extractor_blocks_loopback_ip(self, mock_get):
        with self.assertRaisesRegex(ValueError, "不被允许"):
            extract_generic_media("http://127.0.0.1:8080/internal")
        mock_get.assert_not_called()

    @patch("wanyi_watermark.media_fetch.requests.get")
    def test_xiaohongshu_fetch_page_blocks_private_ip(self, mock_get):
        proc = XiaohongshuProcessor()
        with self.assertRaisesRegex(ValueError, "不被允许"):
            proc._fetch_page("http://10.0.0.1/admin")
        mock_get.assert_not_called()

    @patch("wanyi_watermark.media_fetch.requests.get")
    def test_douyin_parse_share_url_blocks_loopback(self, mock_get):
        proc = DouyinProcessor("test-key")
        with self.assertRaisesRegex(ValueError, "不被允许"):
            proc.parse_share_url("http://127.0.0.1/secret")
        mock_get.assert_not_called()

    @patch("wanyi_watermark.media_fetch.requests.get")
    def test_douyin_parse_image_note_blocks_metadata(self, mock_get):
        proc = DouyinProcessor("test-key")
        with self.assertRaisesRegex(ValueError, "不被允许"):
            proc.parse_image_note("http://169.254.169.254/latest/meta-data/")
        mock_get.assert_not_called()

    @patch("wanyi_watermark.media_fetch.is_safe_public_url")
    @patch("wanyi_watermark.media_fetch.requests.get")
    def test_generic_extractor_blocks_redirect_to_private_ip(self, mock_get, mock_safe):
        mock_safe.side_effect = [True, False]
        redirect = MagicMock()
        redirect.status_code = 302
        redirect.headers = {"Location": "http://127.0.0.1/private"}
        mock_get.return_value = redirect

        with self.assertRaisesRegex(ValueError, "重定向目标不被允许"):
            extract_generic_media("https://example.com/share/123")

        redirect.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
