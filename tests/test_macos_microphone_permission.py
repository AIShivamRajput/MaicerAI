import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


def load_macos_injector():
    module_name = "_macos_injector_permission_test"
    module_path = Path(__file__).resolve().parents[1] / "injector_macos.py"
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    fake_pynput = types.ModuleType("pynput")
    fake_keyboard = types.ModuleType("pynput.keyboard")
    fake_keyboard.Controller = MagicMock
    fake_keyboard.Key = types.SimpleNamespace()
    fake_pyperclip = types.ModuleType("pyperclip")

    with patch.dict(
        sys.modules,
        {
            module_name: module,
            "pynput": fake_pynput,
            "pynput.keyboard": fake_keyboard,
            "pyperclip": fake_pyperclip,
        },
    ):
        spec.loader.exec_module(module)
    return module


macos_injector = load_macos_injector()


class MacOSMicrophonePermissionTests(unittest.TestCase):
    def setUp(self):
        self.capture_device = MagicMock()
        self.avfoundation = types.ModuleType("AVFoundation")
        self.avfoundation.AVAuthorizationStatusAuthorized = 3
        self.avfoundation.AVAuthorizationStatusNotDetermined = 0
        self.avfoundation.AVMediaTypeAudio = "audio"
        self.avfoundation.AVCaptureDevice = self.capture_device
        self.modules = patch.dict(sys.modules, {"AVFoundation": self.avfoundation})
        self.modules.start()
        self.addCleanup(self.modules.stop)

    def test_already_authorized_calls_completion(self):
        self.capture_device.authorizationStatusForMediaType_.return_value = 3
        completion = MagicMock()

        macos_injector.request_microphone_access(completion)

        completion.assert_called_once_with(True)
        self.capture_device.requestAccessForMediaType_completionHandler_.assert_not_called()

    def test_undetermined_status_requests_access_asynchronously(self):
        self.capture_device.authorizationStatusForMediaType_.return_value = 0
        completion = MagicMock()

        macos_injector.request_microphone_access(completion)

        self.capture_device.requestAccessForMediaType_completionHandler_.assert_called_once_with(
            "audio", completion
        )

    def test_denied_status_reports_no_access(self):
        self.capture_device.authorizationStatusForMediaType_.return_value = 2
        completion = MagicMock()

        macos_injector.request_microphone_access(completion)

        completion.assert_called_once_with(False)
        self.capture_device.requestAccessForMediaType_completionHandler_.assert_not_called()


if __name__ == "__main__":
    unittest.main()
