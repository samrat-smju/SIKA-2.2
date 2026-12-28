from sika.providers import ProviderConfig, load_provider_config


def test_openai_provider_loads_key_and_configurable_model():
    config = load_provider_config({
        "SIKA_AI_PROVIDER": "openai",
        "OPENAI_API_KEY": "test-key",
        "SIKA_OPENAI_MODEL": "gpt-test-model",
    })

    assert config == ProviderConfig("openai", "gpt-test-model", "test-key")


def test_missing_provider_key_is_reported_without_exposing_secret():
    try:
        load_provider_config({"SIKA_AI_PROVIDER": "anthropic"})
    except ValueError as error:
        assert "ANTHROPIC_API_KEY" in str(error)
        assert "test-key" not in str(error)
    else:
        raise AssertionError("Missing API key should be rejected")


def test_unknown_provider_is_rejected():
    try:
        load_provider_config({"SIKA_AI_PROVIDER": "unknown"})
    except ValueError as error:
        assert "Unsupported AI provider" in str(error)
    else:
        raise AssertionError("Unknown provider should be rejected")
