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


def test_gi_log_field_value_as_string():
    with pytest.raises(TypeError):
        log_field_value_as_string("str")
