"""macOS window context, selection capture, and active-cursor text insertion."""

from __future__ import annotations

import logging
import re
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

import pyperclip
from pynput.keyboard import Controller, Key

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class WindowContext:
    hwnd: int
    process_name: str
    title: str

    @property
    def is_code_target(self) -> bool:
        return self.process_name.casefold() in {
            "com.microsoft.vscode",
            "com.todesktop.230313mzl4w4u92",
            "com.cursor",
            "com.apple.terminal",
            "com.googlecode.iterm2",
            "dev.warp.warp-stable",
            "com.jetbrains.pycharm",
            "com.jetbrains.intellij",
            "com.jetbrains.intellij.ce",
            "visual studio code",
            "cursor",
            "pycharm",
            "intellij idea",
        }

    @property
    def file_extension(self) -> str | None:
        match = re.search(r"\.([A-Za-z0-9]{1,10})(?=$|[\s\-\]])", self.title)
        return f".{match.group(1).lower()}" if match else None

    def is_same_window(self, other: WindowContext) -> bool:
        return (
            self.hwnd == other.hwnd
            and self.process_name.casefold() == other.process_name.casefold()
            and self.title == other.title
        )


@dataclass(frozen=True)
class _LastPaste:
    text: str
    cursor_length: int
    context: WindowContext
    indentation: str
    followup: bool


_last_paste: _LastPaste | None = None
_last_paste_lock = threading.Lock()
_TERMINAL_APPS = {
    "com.apple.terminal",
    "com.googlecode.iterm2",
    "dev.warp.warp-stable",
    "terminal",
    "iterm2",
}


def request_accessibility_permission() -> bool:
    """Prompt for the macOS Accessibility permission needed by global hotkeys."""
    from ApplicationServices import (
        AXIsProcessTrustedWithOptions,
        kAXTrustedCheckOptionPrompt,
    )

    return bool(AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: True}))


def accessibility_permission_granted() -> bool:
    from ApplicationServices import AXIsProcessTrusted

    return bool(AXIsProcessTrusted())


def request_microphone_access(completion: Callable[[bool], None]) -> None:
    """Request microphone access without blocking the hotkey listener."""
    from AVFoundation import (
        AVAuthorizationStatusAuthorized,
        AVAuthorizationStatusNotDetermined,
        AVMediaTypeAudio,
        AVCaptureDevice,
    )

    status = AVCaptureDevice.authorizationStatusForMediaType_(AVMediaTypeAudio)
    if status == AVAuthorizationStatusAuthorized:
        completion(True)
    elif status == AVAuthorizationStatusNotDetermined:
        AVCaptureDevice.requestAccessForMediaType_completionHandler_(
            AVMediaTypeAudio, completion
        )
    else:
        completion(False)


def restore_target_application(context: WindowContext) -> None:
    """Restore the recording target if Maicer's floating UI took focus."""
    from AppKit import NSApplicationActivateIgnoringOtherApps, NSRunningApplication

    active_context = get_active_window_context()
    if active_context.process_name.casefold() != "com.maicer.ai":
        return
    application = NSRunningApplication.runningApplicationWithProcessIdentifier_(
        context.hwnd
    )
    if application is None or not application.activateWithOptions_(
        NSApplicationActivateIgnoringOtherApps
    ):
        raise RuntimeError("Could not restore focus to the active application.")
    time.sleep(0.1)


def _same_window_handle(left: WindowContext, right: WindowContext) -> bool:
    return left.hwnd == right.hwnd and left.process_name.casefold() == right.process_name.casefold()


def get_active_window_context() -> WindowContext:
    from AppKit import NSWorkspace
    from Quartz import (
        CGWindowListCopyWindowInfo,
        kCGNullWindowID,
        kCGWindowListExcludeDesktopElements,
        kCGWindowListOptionOnScreenOnly,
    )

    application = NSWorkspace.sharedWorkspace().frontmostApplication()
    if application is None:
        raise RuntimeError("There is no active application window.")
    process_id = int(application.processIdentifier())
    bundle_id = application.bundleIdentifier()
    process_name = str(bundle_id or application.localizedName() or "unknown")
    title = str(application.localizedName() or process_name)
    window_list = CGWindowListCopyWindowInfo(
        kCGWindowListOptionOnScreenOnly | kCGWindowListExcludeDesktopElements,
        kCGNullWindowID,
    )
    for window in window_list or ():
        if (
            int(window.get("kCGWindowOwnerPID", -1)) == process_id
            and int(window.get("kCGWindowLayer", -1)) == 0
        ):
            title = str(window.get("kCGWindowName") or title)
            break
    return WindowContext(process_id, process_name, title)


def _clipboard_change_count() -> int:
    from AppKit import NSPasteboard

    return int(NSPasteboard.generalPasteboard().changeCount())


def _copy_selection(keyboard: Controller) -> tuple[str, bool]:
    try:
        original_clipboard = pyperclip.paste()
    except pyperclip.PyperclipException:
        original_clipboard = ""
    sequence_before = _clipboard_change_count()
    try:
        with keyboard.pressed(Key.cmd):
            keyboard.press("c")
            keyboard.release("c")
        time.sleep(0.1)
        copied_text = pyperclip.paste()
        changed = _clipboard_change_count() != sequence_before
        return copied_text, changed
    finally:
        pyperclip.copy(original_clipboard)


def get_last_pasted_text(expected_window: WindowContext) -> str | None:
    with _last_paste_lock:
        last_paste = _last_paste
    if (
        last_paste
        and last_paste.followup
        and _same_window_handle(last_paste.context, expected_window)
    ):
        return last_paste.text
    return None


def capture_selected_text(context: WindowContext) -> str | None:
    if context.process_name.casefold() in _TERMINAL_APPS:
        return None
    copied_text, changed = _copy_selection(Controller())
    return copied_text if changed and copied_text else None


def _read_cursor_indentation(keyboard: Controller, original_clipboard: str) -> str:
    sequence_before = _clipboard_change_count()
    selection_created = False
    try:
        keyboard.press(Key.shift)
        try:
            with keyboard.pressed(Key.cmd):
                keyboard.press(Key.left)
                keyboard.release(Key.left)
        finally:
            keyboard.release(Key.shift)
        with keyboard.pressed(Key.cmd):
            keyboard.press("c")
            keyboard.release("c")
        time.sleep(0.05)
        if _clipboard_change_count() == sequence_before:
            return ""
        prefix = pyperclip.paste()
        selection_created = not prefix.endswith(("\n", "\r"))
        return re.match(r"[ \t]*", prefix).group()
    finally:
        if selection_created:
            keyboard.press(Key.right)
            keyboard.release(Key.right)
        pyperclip.copy(original_clipboard)


def _select_text_and_verify(
    keyboard: Controller, expected_text: str, cursor_length: int
) -> None:
    selection_started = False
    try:
        keyboard.press(Key.shift)
        selection_started = True
        try:
            for _ in range(cursor_length):
                keyboard.press(Key.left)
                keyboard.release(Key.left)
        finally:
            keyboard.release(Key.shift)
        selected_text, _ = _copy_selection(keyboard)
        normalize = lambda value: value.replace("\r\n", "\n").replace("\r", "\n")
        if normalize(selected_text) != normalize(expected_text):
            raise RuntimeError(
                "The cursor moved since the previous code block was pasted; "
                "the existing text was not replaced."
            )
    except Exception:
        if selection_started:
            keyboard.press(Key.right)
            keyboard.release(Key.right)
        raise


def _select_previous_paste(keyboard: Controller, last_paste: _LastPaste) -> None:
    _select_text_and_verify(keyboard, last_paste.text, last_paste.cursor_length)


def _press_character(keyboard: Controller, character: str) -> None:
    if character == "\n":
        key = Key.enter
    elif character == "\t":
        key = Key.tab
    else:
        keyboard.type(character)
        return
    keyboard.press(key)
    keyboard.release(key)


class StreamingTextInjector:
    def __init__(
        self,
        expected_window: WindowContext,
        *,
        replace_last: bool = False,
        track_for_followup: bool = False,
        indent_code: bool = False,
    ) -> None:
        self._expected_window = expected_window
        self._replace_last = replace_last
        self._track_for_followup = track_for_followup
        self._keyboard = Controller()
        try:
            self._original_clipboard = pyperclip.paste()
        except pyperclip.PyperclipException:
            self._original_clipboard = ""
        self._last_paste = None
        self._replacement_started = False
        self._indentation = ""
        restore_target_application(expected_window)
        if not _same_window_handle(expected_window, get_active_window_context()):
            raise RuntimeError("The active window changed before text insertion started.")
        if replace_last:
            with _last_paste_lock:
                self._last_paste = _last_paste
            if (
                not self._last_paste
                or not _same_window_handle(self._last_paste.context, expected_window)
            ):
                raise RuntimeError("The previous code block is no longer available to replace.")
            self._indentation = self._last_paste.indentation
        elif indent_code:
            try:
                self._indentation = _read_cursor_indentation(
                    self._keyboard, self._original_clipboard
                )
            except Exception:
                logger.exception("Could not read the cursor line indentation")
        self._full_text = ""
        self._typed_text = ""
        self._typing_error: Exception | None = None
        self._failed_character: str | None = None
        self._finished = False
        self._at_line_start = False
        self._first_line = True
        self._pending_whitespace = ""

    def write(self, token: str) -> None:
        if self._finished or not token:
            return
        self._ensure_active_window()
        if self._replace_last and not self._replacement_started:
            _select_previous_paste(self._keyboard, self._last_paste)
            self._replacement_started = True
        for character in token.replace("\r\n", "\n").replace("\r", "\n"):
            if character.isspace():
                self._pending_whitespace += character
            else:
                self._emit_pending_whitespace()
                self._emit_character(character)

    def _emit_pending_whitespace(self) -> None:
        pending, self._pending_whitespace = self._pending_whitespace, ""
        for character in pending:
            self._emit_character(character)

    def _emit_character(self, character: str) -> None:
        if character == "\n":
            self._full_text += character
            self._type_or_record(character)
            self._at_line_start = True
            self._first_line = False
            return
        if self._at_line_start and self._indentation:
            self._full_text += self._indentation
            for indent_character in self._indentation:
                self._type_or_record(indent_character)
        self._at_line_start = False
        if self._first_line and self._indentation and character in " \t":
            return
        self._first_line = False
        self._full_text += character
        self._type_or_record(character)

    def _type_or_record(self, character: str) -> None:
        if self._typing_error:
            return
        try:
            _press_character(self._keyboard, character)
            self._typed_text += character
        except Exception as error:
            logger.exception("Simulated text entry failed; switching to clipboard paste")
            self._typing_error = error
            self._failed_character = character

    def _format_text(self, text: str) -> str:
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        if not self._indentation:
            return normalized
        lines = normalized.split("\n")
        lines[0] = lines[0].lstrip(" \t")
        return "\n".join(
            [lines[0], *(f"{self._indentation}{line}" if line else "" for line in lines[1:])]
        )

    def _ensure_active_window(self) -> None:
        restore_target_application(self._expected_window)
        if not _same_window_handle(self._expected_window, get_active_window_context()):
            raise RuntimeError(
                "The active window changed while Maicer was streaming; "
                "text entry was stopped."
            )

    def _paste_clipboard(self, text: str) -> None:
        pyperclip.copy(text)
        with self._keyboard.pressed(Key.cmd):
            self._keyboard.press("v")
            self._keyboard.release("v")
        time.sleep(0.1)

    def _replace_partial(self, full_text: str) -> None:
        if self._replace_last and not self._replacement_started:
            _select_previous_paste(self._keyboard, self._last_paste)
            self._replacement_started = True
        candidates = [self._typed_text]
        if self._failed_character:
            candidates.append(self._typed_text + self._failed_character)
        if not self._typed_text:
            self._paste_clipboard(full_text)
            return
        for candidate in dict.fromkeys(candidates):
            try:
                _select_text_and_verify(self._keyboard, candidate, len(candidate))
                self._paste_clipboard(full_text)
                return
            except RuntimeError:
                continue
        raise RuntimeError(
            "Could not safely replace the partially streamed text; "
            "the clipboard fallback was not applied."
        )

    def finish(self, text: str) -> int:
        if self._finished:
            return 0
        if not text:
            self._finished = True
            self._restore_clipboard()
            return 0
        try:
            self._ensure_active_window()
            full_text = self._format_text(text)
            if not self._full_text or self._typing_error or self._full_text != full_text:
                self._replace_partial(full_text)
            self._remember(full_text)
            self._finished = True
            return len(full_text)
        except Exception:
            logger.exception("Could not finish streamed text insertion")
            raise
        finally:
            self._restore_clipboard()

    def abort(self) -> None:
        if self._finished:
            return
        self._finished = True
        try:
            active_window_matches = _same_window_handle(
                self._expected_window, get_active_window_context()
            )
        except Exception:
            active_window_matches = False
        if not active_window_matches:
            self._restore_clipboard()
            return
        try:
            if self._replace_last and self._last_paste and self._typed_text:
                self._replace_partial(self._last_paste.text)
            elif self._replacement_started and not self._typed_text:
                self._keyboard.press(Key.right)
                self._keyboard.release(Key.right)
            elif self._typed_text:
                _select_text_and_verify(self._keyboard, self._typed_text, len(self._typed_text))
                self._keyboard.press(Key.backspace)
                self._keyboard.release(Key.backspace)
        except Exception:
            logger.exception("Could not remove partial streamed text")
        finally:
            self._restore_clipboard()

    def _remember(self, text: str) -> None:
        global _last_paste
        with _last_paste_lock:
            _last_paste = _LastPaste(
                text,
                len(text),
                self._expected_window,
                self._indentation,
                self._track_for_followup,
            )

    def _restore_clipboard(self) -> None:
        try:
            pyperclip.copy(self._original_clipboard)
        except Exception:
            logger.exception("Could not restore the clipboard after text insertion")


def undo_last_paste(
    expected_window: WindowContext, expected_character_count: int | None = None
) -> int:
    global _last_paste
    if not _same_window_handle(expected_window, get_active_window_context()):
        raise RuntimeError("The active window changed; the last paste was not undone.")
    with _last_paste_lock:
        last_paste = _last_paste
    if not last_paste or not _same_window_handle(last_paste.context, expected_window):
        raise RuntimeError("There is no recent Maicer paste to undo.")
    if (
        expected_character_count is not None
        and expected_character_count != last_paste.cursor_length
    ):
        raise RuntimeError("The last pasted text no longer matches the tracked character count.")
    original_clipboard = pyperclip.paste()
    keyboard = Controller()
    try:
        _select_previous_paste(keyboard, last_paste)
        keyboard.press(Key.backspace)
        keyboard.release(Key.backspace)
    finally:
        pyperclip.copy(original_clipboard)
    with _last_paste_lock:
        _last_paste = None
    return last_paste.cursor_length
