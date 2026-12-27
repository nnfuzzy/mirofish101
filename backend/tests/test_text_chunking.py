"""split_text_into_chunks must terminate for every overlap the API accepts (upstream #1025)."""

import signal

import pytest

from app.utils.file_parser import split_text_into_chunks


@pytest.fixture(autouse=True)
def fail_instead_of_hanging():
    def on_alarm(_signum, _frame):
        raise TimeoutError("split_text_into_chunks did not terminate")

    previous = signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, 2)
    yield
    signal.setitimer(signal.ITIMER_REAL, 0)
    signal.signal(signal.SIGALRM, previous)


def test_sentence_break_inside_the_overlap_does_not_loop():
    text = ("a" * 170) + ". " + ("b" * 20000)
    chunks = split_text_into_chunks(text, chunk_size=500, overlap=160)

    # Steps of 500 - 160 cover the text in about 60 chunks. Creeping forward one
    # character at a time would also terminate, but every chunk is paid for in Zep.
    assert len(chunks) <= 62
    assert chunks[0].startswith("a")
    assert text.endswith(chunks[-1])


@pytest.mark.parametrize("overlap", [0, 50, 150, 160, 300, 499])
@pytest.mark.parametrize("numbers_per_sentence", [2, 28, 43, 83])
def test_every_accepted_overlap_terminates_and_loses_nothing(overlap, numbers_per_sentence):
    # Running numbers make every stretch of the text unique, so a chunk has one position.
    text = "".join(
        f"{n:06d}" + (". " if n % numbers_per_sentence == 0 else "") for n in range(1, 700)
    )
    chunks = split_text_into_chunks(text, chunk_size=500, overlap=overlap)

    covered = 0
    for chunk in chunks:
        position = text.index(chunk)
        assert not text[covered:position].strip(), "text lost between two chunks"
        covered = max(covered, position + len(chunk))
    assert not text[covered:].strip(), "text lost at the end"


def test_default_overlap_still_ends_chunks_on_a_sentence():
    text = ("a" * 400) + ". " + ("b" * 600)
    assert split_text_into_chunks(text, 500, 50)[0] == ("a" * 400) + "."
