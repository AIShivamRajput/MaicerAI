import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from model_manager import ModelManager


class ModelManagerMacOSTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.home = Path(self.temporary_directory.name)
        self.keyring = MagicMock()
        self.keyring.get_password.return_value = None
        self.keyring_module = patch.dict(sys.modules, {"keyring": self.keyring})
        self.keyring_module.start()
        self.platform = patch("model_manager.sys.platform", "darwin")
        self.platform.start()
        self.home_path = patch("model_manager.Path.home", return_value=self.home)
        self.home_path.start()
        self.addCleanup(self.temporary_directory.cleanup)
        self.addCleanup(self.keyring_module.stop)
        self.addCleanup(self.platform.stop)
        self.addCleanup(self.home_path.stop)

    def test_uses_macos_application_support_for_settings_and_models(self):
        manager = ModelManager()

        self.assertEqual(
            manager.settings_dir,
            self.home / "Library" / "Application Support" / "Maicer",
        )
        self.assertEqual(manager.models_dir, manager.settings_dir / "models")

    def test_endpoint_key_is_stored_in_keychain_not_settings_json(self):
        manager = ModelManager()
        settings = manager.settings.copy()
        settings["endpoint_url"] = "https://example.test/v1"
        settings["endpoint_model"] = "test-model"
        settings["endpoint_api_key"] = "secret-value"
        self.keyring.get_password.return_value = None

        manager.save_settings(settings)

        self.keyring.set_password.assert_called_once_with(
            "com.maicer.ai", "endpoint_api_key", "secret-value"
        )
        saved = json.loads(manager.settings_path.read_text(encoding="utf-8"))
        self.assertEqual(saved["endpoint_api_key"], "")
        self.assertTrue(saved["endpoint_api_key_keychain"])
        self.assertNotIn("secret-value", manager.settings_path.read_text(encoding="utf-8"))

    def test_restores_endpoint_key_from_keychain(self):
        manager = ModelManager()
        settings = manager.settings.copy()
        settings["endpoint_url"] = "https://example.test/v1"
        settings["endpoint_model"] = "test-model"
        settings["endpoint_api_key"] = "secret-value"
        manager.save_settings(settings)
        self.keyring.get_password.return_value = "secret-value"

        reloaded = ModelManager()

        self.assertEqual(reloaded.settings["endpoint_api_key"], "secret-value")


if __name__ == "__main__":
    unittest.main()
