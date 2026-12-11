import asyncio
import threading
import gi
import logging
from gi.events import GLibEventLoop

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Application(Gtk.Application):
    def do_activate(self):
        window = Gtk.ApplicationWindow(application=self)
        self.progress = Gtk.ProgressBar(show_text=True)
        self.loop = asyncio.get_running_loop()

        window.set_child(self.progress)
        window.present()

        thread = threading.Thread(target=self.example_target, daemon=True)
        thread.start()

    def update_progress(self, i):
        logger.info("Updating progress from %r", threading.current_thread())
        self.progress.pulse()
        self.progress.set_text(str(i))

    async def example_task(self):
        logger.info("Task running in %r", threading.current_thread())
        for i in range(50):
            self.loop.call_soon(self.update_progress, i)
            await asyncio.sleep(0.2)

    def example_target(self):
        # A new GLib.MainContext is created as the thread has none
        thread_loop = GLibEventLoop()
        # Does GLib.MainContext.set_thread_default() and runs a GLib.MainLoop
        thread_loop.run_until_complete(self.example_task())


app = Application()
with GLibEventLoop():
    app.run()
