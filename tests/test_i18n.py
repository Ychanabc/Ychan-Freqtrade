from __future__ import annotations

from freqtrade.i18n import _, get_locale, locale_context


def test_i18n_default_locale_is_en() -> None:
    assert get_locale() == "en"


def test_i18n_zh_cn_translation() -> None:
    assert _("Bot Control") == "Bot Control"
    with locale_context("zh_CN"):
        assert get_locale() == "zh_CN"
        assert _("Bot Control") == "机器人控制"


def test_i18n_unknown_locale_falls_back_to_en() -> None:
    with locale_context("does_not_exist"):
        assert get_locale() == "en"
        assert _("Bot Control") == "Bot Control"
