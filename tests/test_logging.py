import logging
import pytest
import testhelper

# NB. Logging has been configured in conftest.py.


@pytest.mark.thread_unsafe
def test_logging(caplog):
    caplog.set_level(logging.INFO)

    testhelper.log_message("This is a call")
    record = caplog.records[0]

    assert record.levelno == logging.INFO
    assert record.name == "gi.repository.testhelper"
    assert record.message == "This is a call"
