import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from image2lib import config as config_module
from image2lib.config import APIConfig, build_endpoint, normalize_base_url, parse_extra_headers, resolve_model_family


class ConfigTests(unittest.TestCase):
    def test_dotenv_ignores_blank_process_settings(self):
        cases = [
            ({}, "fake-file-key", "https://file.example/v1"),
            ({"IMAGE_API_KEY": "", "IMAGE_API_BASE_URL": "  "}, "fake-file-key", "https://file.example/v1"),
            ({"IMAGE_API_KEY": "fake-process-key", "IMAGE_API_BASE_URL": "https://process.example/v1"},
             "fake-process-key", "https://process.example/v1"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text(
                "IMAGE_API_KEY=fake-file-key\nIMAGE_API_BASE_URL=https://file.example/v1\n", encoding="utf-8"
            )
            with patch.object(config_module, "_resolve_skill_root", return_value=root), \
                 patch.object(Path, "cwd", return_value=root):
                for env, key, url in cases:
                    with self.subTest(env=env), patch.dict(os.environ, env, clear=True):
                        cfg = APIConfig.from_env()
                        self.assertEqual((cfg.api_key, cfg.base_url), (key, url))

    def test_provider_chain_blank_key_uses_project_dotenv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "project"
            project.mkdir()
            (root / ".env").write_text(
                "IMAGE_API_PROVIDERS=relay\nIMAGE_API_RELAY_BASE_URL=https://relay.example/v1\n"
                "IMAGE_API_RELAY_KEY=\n", encoding="utf-8"
            )
            (project / ".env").write_text("IMAGE_API_RELAY_KEY=fake-project-key\n", encoding="utf-8")
            with patch.object(config_module, "_resolve_skill_root", return_value=root), \
                 patch.object(Path, "cwd", return_value=project), \
                 patch.dict(os.environ, {"IMAGE_API_RELAY_KEY": "   "}, clear=True):
                self.assertEqual(APIConfig.from_env().api_key, "fake-project-key")

    def test_normalize_base_url(self):
        self.assertEqual(normalize_base_url("https://example.com/v1/"), "https://example.com/v1")

    def test_build_generation_endpoint(self):
        self.assertEqual(
            build_endpoint("https://example.com/v1", "generation"),
            "https://example.com/v1/images/generations",
        )

    def test_switch_full_endpoint_kind(self):
        self.assertEqual(
            build_endpoint("https://example.com/v1/images/generations", "edit"),
            "https://example.com/v1/images/edits",
        )

    def test_parse_headers(self):
        self.assertEqual(parse_extra_headers('{"X-Test":123}'), {"X-Test": "123"})

    def test_alias_model_family(self):
        self.assertEqual(resolve_model_family("image-2", "gpt-image-2"), "gpt-image-2")

    def test_gpt_image_25_flare_family(self):
        self.assertEqual(resolve_model_family("gpt-image-2.5-flare", "auto"), "gpt-image-2.5")

    def test_gpt_image_25_sunburst_snapshot_family(self):
        self.assertEqual(
            resolve_model_family("gpt-image-2.5-sunburst-2026-09-08", "auto"),
            "gpt-image-2.5",
        )

    def test_unrecognized_auto_alias_is_generic(self):
        self.assertEqual(resolve_model_family("image-2", "auto"), "generic")

    def test_unrecognized_alias_warns(self):
        config = APIConfig(api_key="", model="image-2", model_family="auto")
        warnings = config.validate(require_key=False)
        self.assertTrue(any("IMAGE_API_MODEL_FAMILY" in warning for warning in warnings))


if __name__ == "__main__":
    unittest.main()
