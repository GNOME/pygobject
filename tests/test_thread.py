import os
import subprocess
import sys
import unittest
import pytest

from gi.repository import GLib

import testhelper


def _set_property_and_wait():
    obj = testhelper.get_test_thread()
    callbacks = []
    obj.connect("from-thread", lambda *_: callbacks.append(True))
    obj.set_property("emit-and-wait", True)
    assert callbacks == [True]


def test_set_property_releases_gil():
    # A setter holding the GIL would wait forever for the Python callback.
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from test_thread import _set_property_and_wait as f; f()",
        ],
        env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
        timeout=10,
        check=True,
    )


class TestThread(unittest.TestCase):
    def setUp(self):
        self.main = GLib.MainLoop()
        self.called = False

    def from_thread_cb(self, test, enum):
        assert test == self.obj
        assert int(enum) == 0
        assert type(enum) is not int
        self.called = True
        GLib.idle_add(self.timeout_cb)

    def idle_cb(self):
        self.obj = testhelper.get_test_thread()
        self.obj.connect("from-thread", self.from_thread_cb)
        self.obj.emit("emit-signal")

    @pytest.mark.thread_unsafe  # runs main loop
    def test_extension_module(self):
        GLib.idle_add(self.idle_cb)
        GLib.timeout_add(2000, self.timeout_cb)
        self.main.run()
        self.assertTrue(self.called)

    def timeout_cb(self):
        self.main.quit()
