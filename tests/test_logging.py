import logging
import pytest
import testhelper
from gi._gi import log_field_value_as_string


# NB. Logging has been configured in conftest.py.


@pytest.mark.thread_unsafe
def test_logging(caplog):
    caplog.set_level(logging.INFO)

    testhelper.log_message("This is a call")
    record = caplog.records[0]

    assert record.levelno == logging.INFO
    assert record.name == "gi.repository.testhelper"
    assert record.message == "This is a call"
    assert record.module == "testhelpermodule"
    assert record.filename == "testhelpermodule.c"
    assert record.pathname == "tests/testhelpermodule.c"
    assert record.lineno == 762
    assert record.funcName == "_wrap_log_message"


@pytest.mark.thread_unsafe
def test_log_message_with_bytes(caplog):
    caplog.set_level(logging.INFO)

    testhelper.log_message_with_bytes("Just a log message")
    record = caplog.records[0]

    assert record.levelno == logging.INFO
    assert record.message == "b'Just a log message'"
    assert record.funcName == b"\xe2(\xa1"
    assert record.filename == "b'testhelpermodule.c'"


def test_gi_log_field_value_as_string():
    with pytest.raises(TypeError):
        log_field_value_as_string("str")
