from sika.voice import language_tag


def test_bangla_language_tag_uses_bangladesh_locale():
    assert language_tag("bn") == "bn-BD"


def test_english_language_tag_uses_us_locale():
    assert language_tag("en") == "en-US"


def test_unknown_language_is_rejected():
    try:
        language_tag("fr")
    except ValueError as error:
        assert "Unsupported language" in str(error)
    else:
        raise AssertionError("Unsupported language should be rejected")
