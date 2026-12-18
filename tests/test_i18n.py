from jarvis import i18n


def test_detect_lang_russian():
    assert i18n.detect_lang("Привет, как дела?") == "ru"


def test_detect_lang_english():
    assert i18n.detect_lang("Hello there") == "en"


def test_detect_lang_mixed_prefers_russian():
    assert i18n.detect_lang("hello привет") == "ru"


def test_strings_all_languages_cover_all_keys():
    en = set(i18n.STRINGS["en"])
    ru = set(i18n.STRINGS["ru"])
    assert en == ru


def test_t_formats_placeholders():
    text = i18n.t("ru", "remind_set", when="10м", text="позвонить")
    assert "10м" in text and "позвонить" in text


def test_t_falls_back_to_english():
    assert i18n.t("de", "forget_done") == i18n.t("en", "forget_done")


def test_cyrillic_units_parse():
    from jarvis import reminders

    assert reminders.parse_duration("10м") == 600
    assert reminders.parse_duration("2ч") == 7200
    assert reminders.parse_duration("1д") == 86400
