from sika.security import PermissionPolicy, Risk


def test_safe_allowlisted_action_can_run_without_prompt():
    decision = PermissionPolicy().evaluate("open_app", "notepad")

    assert decision.risk is Risk.SAFE
    assert decision.requires_approval is False
    assert decision.allowed is True


def test_file_move_requires_user_approval():
    decision = PermissionPolicy().evaluate("move_file", "C:/Users/Test/a.txt")

    assert decision.risk is Risk.CONFIRM
    assert decision.requires_approval is True
    assert decision.allowed is True


def test_destructive_actions_always_require_approval():
    decision = PermissionPolicy().evaluate("delete_file", "C:/Users/Test/a.txt")

    assert decision.risk is Risk.DESTRUCTIVE
    assert decision.requires_approval is True


def test_unknown_or_arbitrary_shell_actions_are_blocked():
    policy = PermissionPolicy()

    assert policy.evaluate("run_shell", "format C:").allowed is False
    assert policy.evaluate("unknown_action", "anything").allowed is False
