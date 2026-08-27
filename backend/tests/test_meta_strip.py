from app.services.functions.common import strip_meta_announcement


def test_strips_korean_lens_selection_sentence() -> None:
    text = "Rearrange / Reverse 렌즈를 선택했습니다. 순서를 뒤집으면 어떨까요?"
    assert strip_meta_announcement(text) == "순서를 뒤집으면 어떨까요?"


def test_strips_korean_verb_then_technique() -> None:
    text = "제가 선택한 기법은 SCAMPER입니다. 이 아이디어를 뒤집어볼까요?"
    assert strip_meta_announcement(text) == "이 아이디어를 뒤집어볼까요?"


def test_strips_english_announcement() -> None:
    text = "I applied the SCAMPER lens here. What if we reverse the order?"
    assert strip_meta_announcement(text) == "What if we reverse the order?"


def test_keeps_normal_challenger_content() -> None:
    text = "사용자가 항상 로그인한다고 가정하고 있어요. 정말 그럴까요?"
    assert strip_meta_announcement(text) == text


def test_does_not_strip_product_feature_mention() -> None:
    # "기능" = the product feature being designed, "사용" = users using it.
    # This must NOT be treated as an internal technique announcement.
    text = "이 기능을 사용하는 사용자는 누구일까요? 더 좁혀볼까요?"
    assert strip_meta_announcement(text) == text


def test_announcement_only_message_is_not_blanked() -> None:
    text = "Rearrange 렌즈를 선택했습니다."
    # Nothing left after stripping -> keep original rather than show empty.
    assert strip_meta_announcement(text) == text


def test_empty_text_passthrough() -> None:
    assert strip_meta_announcement("") == ""
