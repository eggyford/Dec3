from app.models import ModerationStatus
from app.moderation.filter import moderate_text


def test_clean_message_allowed():
    result = moderate_text("Love this photo, great lighting!")
    assert result.status == ModerationStatus.ALLOWED


def test_threat_blocked():
    result = moderate_text("just kys already")
    assert result.status == ModerationStatus.BLOCKED


def test_spaced_out_evasion_blocked():
    result = moderate_text("go k.i.l.l yourself")
    assert result.status == ModerationStatus.BLOCKED


def test_leetspeak_evasion_blocked():
    result = moderate_text("ky5 lol")
    assert result.status == ModerationStatus.BLOCKED


def test_single_mild_insult_flagged():
    result = moderate_text("you're kind of an idiot tbh")
    assert result.status == ModerationStatus.FLAGGED


def test_repeated_mild_insults_blocked():
    result = moderate_text("you are such a stupid ugly loser")
    assert result.status == ModerationStatus.BLOCKED


def test_shouted_insult_blocked():
    result = moderate_text("YOU ARE SUCH AN IDIOTTTTT")
    assert result.status == ModerationStatus.BLOCKED


def test_targeted_harassment_phrase_blocked():
    result = moderate_text("nobody likes you, just leave")
    assert result.status == ModerationStatus.BLOCKED
