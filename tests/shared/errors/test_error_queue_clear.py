from scpipy.shared.errors import ErrorQueue, ScpiError


def test_queue_clear(
    queue: ErrorQueue,
    sample_errors: list[ScpiError],
    no_error: str,
):
    error = sample_errors[0]

    queue.put(error)
    queue.clear()
    assert queue.get() == no_error


def test_clear_on_empty_queue(queue: ErrorQueue, no_error: str):
    queue.clear()
    assert queue.get() == no_error


def test_put_after_clear(queue: ErrorQueue, sample_errors: list[ScpiError]):
    error = sample_errors[0]

    queue.clear()
    queue.put(error)

    assert queue.get() == str(error)
