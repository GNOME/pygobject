# -*- Mode: Python; py-indent-offset: 4 -*-
# pygobject - Python bindings for the GObject library
# Copyright (C) 2026 Arjan Molenaar <amolenaar@gnome.org>
#
#   gi/logging.py: GLib to Python logging bridge
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, see <http://www.gnu.org/licenses/>.

import logging

from gi.repository import GLib

logger = logging.getLogger("gi")
_logging_enabled = False


def configure():
    """Configure PyGobjects log writer as default log writer for GLib"""
    global _logging_enabled
    if _logging_enabled:
        logger.warning("GLib logger has been configured already")
        return

    _logging_enabled = True

    convert_log_level = {
        GLib.LogLevelFlags.LEVEL_DEBUG: logging.DEBUG,
        GLib.LogLevelFlags.LEVEL_MESSAGE: logging.INFO,
        GLib.LogLevelFlags.LEVEL_INFO: logging.INFO,
        GLib.LogLevelFlags.LEVEL_WARNING: logging.WARNING,
        GLib.LogLevelFlags.LEVEL_ERROR: logging.ERROR,
        GLib.LogLevelFlags.LEVEL_CRITICAL: logging.CRITICAL,
    }

    def log_writer_func(log_level: GLib.LogLevelFlags, fields: dict[str, str | bytes]):
        logger.log(
            convert_log_level[log_level],
            fields.get("MESSAGE", f"No message provided: {fields}"),
            extra=fields,
        )
        return GLib.LogWriterOutput.HANDLED

    GLib.log_set_writer_func(log_writer_func)
