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


def test_unknown_application_is_not_launched():
    runner = RecordingRunner()

    try:
        launch_allowlisted_app("powershell", runner=runner)
    except ValueError as error:
        assert "not allowlisted" in str(error)
    else:
        raise AssertionError("Unknown application should be rejected")

    assert runner.calls == []
