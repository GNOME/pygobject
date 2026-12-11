import threading
import time
import gi
import logging

gi.require_version("Gtk", "4.0")
from gi.repository import GLib, Gtk

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Application(Gtk.Application):
    def do_activate(self):
        window = Gtk.ApplicationWindow(application=self)
        self.progress = Gtk.ProgressBar(show_text=True)

        window.set_child(self.progress)
        window.present()

        thread = threading.Thread(target=self.example_target, daemon=True)
        thread.start()

    def update_progress(self, i):
        logging.info(f"Updating progress from {threading.current_thread()}")
        self.progress.pulse()
        self.progress.set_text(str(i))

    def example_target(self):
        logging.info(f"Task running in {threading.current_thread()}")
        for i in range(50):
            GLib.idle_add(self.update_progress, i)
            time.sleep(0.2)


app = Application()
app.run()
