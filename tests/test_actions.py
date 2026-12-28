from sika.actions import launch_allowlisted_app


class RecordingRunner:
    def __init__(self):
        self.calls = []

    def __call__(self, args, **kwargs):
        self.calls.append((args, kwargs))


def test_launch_notepad_uses_fixed_executable_without_shell():
    runner = RecordingRunner()

    result = launch_allowlisted_app("notepad", runner=runner)

    assert result is True
    assert runner.calls[0][0] == ["notepad.exe"]
    assert runner.calls[0][1]["shell"] is False
    assert runner.calls[0][1]["close_fds"] is True


def test_all_allowlisted_apps_use_only_their_fixed_executable():
    expected = {
        "notepad": ["notepad.exe"],
        "calculator": ["calc.exe"],
        "explorer": ["explorer.exe"],
    }

    for app_name, executable in expected.items():
        runner = RecordingRunner()

        assert launch_allowlisted_app(app_name, runner=runner) is True
        assert runner.calls == [(executable, {"shell": False, "close_fds": True})]


def test_application_name_is_trimmed_and_case_insensitive():
    runner = RecordingRunner()

    assert launch_allowlisted_app("  CALCULATOR  ", runner=runner) is True
    assert runner.calls[0][0] == ["calc.exe"]


def test_unknown_application_is_not_launched():
    runner = RecordingRunner()

    try:
        launch_allowlisted_app("powershell", runner=runner)
    except ValueError as error:
        assert "not allowlisted" in str(error)
    else:
        raise AssertionError("Unknown application should be rejected")

    assert runner.calls == []


def test_blank_application_is_rejected():
    runner = RecordingRunner()

    try:
        launch_allowlisted_app("   ", runner=runner)
    except ValueError as error:
        assert "not allowlisted" in str(error)
    else:
        raise AssertionError("Blank application should be rejected")

    assert runner.calls == []
