=======
Logging
=======

GLib has it's own logging facility. Those logs can be forwarded to Python.

The ``gi.logging`` module makes it easy to handle GLib logging with Python's
:mod:`python:logging` module.

To enable logging:

.. code-block:: python

    import gi.logging

    gi.logging.configure()


This will map messages to info, warnings to warnings, etc.

Once configured, logs are available under the `gi.repository.<domain>` namespace,
where ``domain`` is the log domain of the library (``GLib``, ``Gtk``, etc.).
PyGObjects own warnings are logged under the ``gi`` namespace.

.. function:: gi.logging.configure()

    Configure GLib's log writer to forward log messages to Python, where they will be
    handled by Python's :mod:`python:logging` module.
