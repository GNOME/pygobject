# -*- Mode: Python; py-indent-offset: 4 -*-
# vim: tabstop=4 shiftwidth=4 expandtab
#
# Copyright (C) 2012 Canonical Ltd.
# Author: Martin Pitt <martin.pitt@ubuntu.com>
# Copyright (C) 2012-2013 Simon Feltman <sfeltman@src.gnome.org>
# Copyright (C) 2012 Bastian Winkler <buz@netbuz.org>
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
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA  02110-1301
# USA

from __future__ import annotations

import functools
import warnings
import typing
from collections import namedtuple

from gi.overrides import override, deprecated_attr
from gi.repository import GLib
from gi import PyGIDeprecationWarning
from gi import _propertyhelper as propertyhelper
from gi import _signalhelper as signalhelper
from gi import _gi

# Typing relies on https://github.com/pygobject/pygobject-stubs.
if typing.TYPE_CHECKING:
    # Import stubs for type checking this file.
    # FIXME: For IDE typing support, you need to copy
    # pygobject-stubs/src/gi-stubs/repository/*.pyi to gi/repository/
    from gi.repository import GObject as GObjectModule

    # Type annotations cannot have `GObject.` prefix because they are copied into
    # GObject stubs module which cannot refer to itself. Use type aliases.
    GType: typing.TypeAlias = GObjectModule.GType
    Object = GObjectModule.Object
    ConnectFlags = GObjectModule.ConnectFlags
else:
    from gi.module import get_introspection_module

    GObjectModule = get_introspection_module("GObject")


__all__ = []


# API aliases for backwards compatibility
for name in [
    "markup_escape_text",
    "get_application_name",
    "set_application_name",
    "get_prgname",
    "set_prgname",
    "main_depth",
    "filename_display_basename",
    "filename_display_name",
    "filename_from_utf8",
    "uri_list_extract_uris",
    "MainLoop",
    "MainContext",
    "main_context_default",
    "source_remove",
    "Source",
    "Idle",
    "Timeout",
    "PollFD",
    "idle_add",
    "timeout_add",
    "timeout_add_seconds",
    "io_add_watch",
    "child_watch_add",
    "get_current_time",
    "spawn_async",
]:
    globals()[name] = getattr(GLib, name)
    deprecated_attr("GObject", name, "GLib." + name)
    __all__.append(name)

# deprecated constants
for name in [
    "PRIORITY_DEFAULT",
    "PRIORITY_DEFAULT_IDLE",
    "PRIORITY_HIGH",
    "PRIORITY_HIGH_IDLE",
    "PRIORITY_LOW",
    "IO_IN",
    "IO_OUT",
    "IO_PRI",
    "IO_ERR",
    "IO_HUP",
    "IO_NVAL",
    "IO_STATUS_ERROR",
    "IO_STATUS_NORMAL",
    "IO_STATUS_EOF",
    "IO_STATUS_AGAIN",
    "IO_FLAG_APPEND",
    "IO_FLAG_NONBLOCK",
    "IO_FLAG_IS_READABLE",
    "IO_FLAG_IS_WRITEABLE",
    "IO_FLAG_IS_SEEKABLE",
    "IO_FLAG_MASK",
    "IO_FLAG_GET_MASK",
    "IO_FLAG_SET_MASK",
    "SPAWN_LEAVE_DESCRIPTORS_OPEN",
    "SPAWN_DO_NOT_REAP_CHILD",
    "SPAWN_SEARCH_PATH",
    "SPAWN_STDOUT_TO_DEV_NULL",
    "SPAWN_STDERR_TO_DEV_NULL",
    "SPAWN_CHILD_INHERITS_STDIN",
    "SPAWN_FILE_AND_ARGV_ZERO",
    "OPTION_FLAG_HIDDEN",
    "OPTION_FLAG_IN_MAIN",
    "OPTION_FLAG_REVERSE",
    "OPTION_FLAG_NO_ARG",
    "OPTION_FLAG_FILENAME",
    "OPTION_FLAG_OPTIONAL_ARG",
    "OPTION_FLAG_NOALIAS",
    "OPTION_ERROR_UNKNOWN_OPTION",
    "OPTION_ERROR_BAD_VALUE",
    "OPTION_ERROR_FAILED",
    "OPTION_REMAINING",
    "glib_version",
]:
    with warnings.catch_warnings():
        # TODO: this uses deprecated Glib attributes, silence for now
        warnings.simplefilter("ignore", PyGIDeprecationWarning)
        globals()[name] = getattr(GLib, name)
    deprecated_attr("GObject", name, "GLib." + name)
    __all__.append(name)


for name in [
    "G_MININT8",
    "G_MAXINT8",
    "G_MAXUINT8",
    "G_MININT16",
    "G_MAXINT16",
    "G_MAXUINT16",
    "G_MININT32",
    "G_MAXINT32",
    "G_MAXUINT32",
    "G_MININT64",
    "G_MAXINT64",
    "G_MAXUINT64",
]:
    new_name = name.split("_", 1)[-1]
    globals()[name] = getattr(GLib, new_name)
    deprecated_attr("GObject", name, "GLib." + new_name)
    __all__.append(name)

# these are not currently exported in GLib gir, presumably because they are
# platform dependent; so get them from our static bindings
for name in [
    "G_MINFLOAT",
    "G_MAXFLOAT",
    "G_MINDOUBLE",
    "G_MAXDOUBLE",
    "G_MINSHORT",
    "G_MAXSHORT",
    "G_MAXUSHORT",
    "G_MININT",
    "G_MAXINT",
    "G_MAXUINT",
    "G_MINLONG",
    "G_MAXLONG",
    "G_MAXULONG",
    "G_MAXSIZE",
    "G_MINSSIZE",
    "G_MAXSSIZE",
    "G_MINOFFSET",
    "G_MAXOFFSET",
]:
    new_name = name.split("_", 1)[-1]
    globals()[name] = getattr(GLib, new_name)
    deprecated_attr("GObject", name, "GLib." + new_name)
    __all__.append(name)


TYPE_INVALID: GType = GObjectModule.type_from_name("invalid")
TYPE_NONE: GType = GObjectModule.type_from_name("void")
TYPE_INTERFACE: GType = GObjectModule.type_from_name("GInterface")
TYPE_CHAR: GType = GObjectModule.type_from_name("gchar")
TYPE_UCHAR: GType = GObjectModule.type_from_name("guchar")
TYPE_BOOLEAN: GType = GObjectModule.type_from_name("gboolean")
TYPE_INT: GType = GObjectModule.type_from_name("gint")
TYPE_UINT: GType = GObjectModule.type_from_name("guint")
TYPE_LONG: GType = GObjectModule.type_from_name("glong")
TYPE_ULONG: GType = GObjectModule.type_from_name("gulong")
TYPE_INT64: GType = GObjectModule.type_from_name("gint64")
TYPE_UINT64: GType = GObjectModule.type_from_name("guint64")
TYPE_ENUM: GType = GObjectModule.type_from_name("GEnum")
TYPE_FLAGS: GType = GObjectModule.type_from_name("GFlags")
TYPE_FLOAT: GType = GObjectModule.type_from_name("gfloat")
TYPE_DOUBLE: GType = GObjectModule.type_from_name("gdouble")
TYPE_STRING: GType = GObjectModule.type_from_name("gchararray")
TYPE_POINTER: GType = GObjectModule.type_from_name("gpointer")
TYPE_BOXED: GType = GObjectModule.type_from_name("GBoxed")
TYPE_PARAM: GType = GObjectModule.type_from_name("GParam")
TYPE_OBJECT: GType = GObjectModule.type_from_name("GObject")
TYPE_PYOBJECT: GType = GObjectModule.type_from_name("PyObject")
TYPE_GTYPE: GType = GObjectModule.type_from_name("GType")
TYPE_STRV: GType = GObjectModule.type_from_name("GStrv")
TYPE_VARIANT: GType = GObjectModule.type_from_name("GVariant")
TYPE_GSTRING: GType = GObjectModule.type_from_name("GString")
TYPE_VALUE: GType = GObjectModule.Value.__gtype__
TYPE_UNICHAR: GType = TYPE_UINT
__all__ += [
    "TYPE_BOOLEAN",
    "TYPE_BOXED",
    "TYPE_CHAR",
    "TYPE_DOUBLE",
    "TYPE_ENUM",
    "TYPE_FLAGS",
    "TYPE_FLOAT",
    "TYPE_GSTRING",
    "TYPE_GTYPE",
    "TYPE_INT",
    "TYPE_INT64",
    "TYPE_INTERFACE",
    "TYPE_INVALID",
    "TYPE_LONG",
    "TYPE_NONE",
    "TYPE_OBJECT",
    "TYPE_PARAM",
    "TYPE_POINTER",
    "TYPE_PYOBJECT",
    "TYPE_STRING",
    "TYPE_STRV",
    "TYPE_UCHAR",
    "TYPE_UINT",
    "TYPE_UINT64",
    "TYPE_ULONG",
    "TYPE_UNICHAR",
    "TYPE_VALUE",
    "TYPE_VARIANT",
]


# Deprecated, use GLib directly
for name in ["Pid", "GError", "OptionGroup", "OptionContext"]:
    globals()[name] = getattr(GLib, name)
    deprecated_attr("GObject", name, "GLib." + name)
    __all__.append(name)


# Deprecated, use: GObject.ParamFlags.* directly
for name in [
    "PARAM_CONSTRUCT",
    "PARAM_CONSTRUCT_ONLY",
    "PARAM_LAX_VALIDATION",
    "PARAM_READABLE",
    "PARAM_WRITABLE",
]:
    new_name = name.split("_", 1)[-1]
    globals()[name] = getattr(GObjectModule.ParamFlags, new_name)
    deprecated_attr("GObject", name, "GObject.ParamFlags." + new_name)
    __all__.append(name)

# PARAM_READWRITE should come from the gi module but cannot due to:
# https://gitlab.gnome.org/GNOME/gobject-introspection/issues/75
PARAM_READWRITE = GObjectModule.ParamFlags.READABLE | GObjectModule.ParamFlags.WRITABLE
deprecated_attr("GObject", "PARAM_READWRITE", "GObject.ParamFlags.READWRITE")
__all__.append("PARAM_READWRITE")


# Deprecated, use: GObject.SignalFlags.* directly
for name in [
    "SIGNAL_ACTION",
    "SIGNAL_DETAILED",
    "SIGNAL_NO_HOOKS",
    "SIGNAL_NO_RECURSE",
    "SIGNAL_RUN_CLEANUP",
    "SIGNAL_RUN_FIRST",
    "SIGNAL_RUN_LAST",
]:
    new_name = name.split("_", 1)[-1]
    globals()[name] = getattr(GObjectModule.SignalFlags, new_name)
    deprecated_attr("GObject", name, "GObject.SignalFlags." + new_name)
    __all__.append(name)

# Static types
GBoxed = _gi.GBoxed
GEnum = _gi.GEnum
GFlags = _gi.GFlags
GInterface = _gi.GInterface
GObject = _gi.GObject
GObjectWeakRef = _gi.GObjectWeakRef
GPointer = _gi.GPointer
GType = _gi.GType
Warning = _gi.Warning
__all__ += [
    "GBoxed",
    "GEnum",
    "GFlags",
    "GInterface",
    "GObject",
    "GObjectWeakRef",
    "GPointer",
    "GType",
    "Warning",
]


features = {"generic-c-marshaller": True}
list_properties = _gi.list_properties
new = _gi.new
pygobject_version = _gi.pygobject_version
threads_init = GLib.threads_init
type_register = _gi.type_register
__all__ += [
    "features",
    "list_properties",
    "new",
    "pygobject_version",
    "threads_init",
    "type_register",
]


class Value(GObjectModule.Value):
    def __init__(
        self, value_type: GType | None = None, py_value: typing.Any | None = None
    ) -> None:
        GObjectModule.Value.__init__(self)
        if value_type is not None:
            self.init(value_type)
            if py_value is not None:
                self.set_value(py_value)

    @property
    def __g_type(self):
        # XXX: This is the same as self.g_type, but the field marshalling
        # code is currently very slow.
        return _gi._gvalue_get_type(self)

    def set_boxed(self, boxed: GBoxed):
        if not self.__g_type.is_a(TYPE_BOXED):
            warnings.warn(
                "Calling set_boxed() on a non-boxed type deprecated",
                PyGIDeprecationWarning,
                stacklevel=2,
            )
        # Workaround the introspection marshalers inability to know
        # these methods should be marshaling boxed types. This is because
        # the type information is stored on the GValue.
        _gi._gvalue_set(self, boxed)

    def get_boxed(self) -> GBoxed:
        if not self.__g_type.is_a(TYPE_BOXED):
            warnings.warn(
                "Calling get_boxed() on a non-boxed type deprecated",
                PyGIDeprecationWarning,
                stacklevel=2,
            )
        return _gi._gvalue_get(self)

    def set_value(self, py_value: typing.Any) -> None:
        gtype = self.__g_type

        if gtype == TYPE_CHAR:
            self.set_char(py_value)
        elif gtype == TYPE_UCHAR:
            self.set_uchar(py_value)
        elif gtype == TYPE_STRING:
            if not isinstance(py_value, str) and py_value is not None:
                raise TypeError(f"Expected string but got {py_value}{type(py_value)}")
            _gi._gvalue_set(self, py_value)
        elif gtype == TYPE_PARAM:
            self.set_param(py_value)
        elif gtype.is_a(TYPE_FLAGS):
            self.set_flags(py_value)
        elif gtype == TYPE_POINTER:
            self.set_pointer(py_value)
        elif gtype == TYPE_GTYPE:
            self.set_gtype(py_value)
        elif gtype == TYPE_VARIANT:
            self.set_variant(py_value)
        else:
            # Fall back to _gvalue_set which handles some more cases
            # like fundamentals for which a converter is registered
            try:
                _gi._gvalue_set(self, py_value)
            except TypeError:
                if gtype == TYPE_INVALID:
                    raise TypeError("GObject.Value needs to be initialized first")
                raise

    def get_value(self) -> typing.Any:
        gtype = self.__g_type

        if gtype == TYPE_CHAR:
            return self.get_char()
        if gtype == TYPE_UCHAR:
            return self.get_uchar()
        if gtype == TYPE_PARAM:
            return self.get_param()
        if gtype.is_a(TYPE_ENUM):
            return self.get_enum()
        if gtype.is_a(TYPE_FLAGS):
            return self.get_flags()
        if gtype == TYPE_POINTER:
            return self.get_pointer()
        if gtype == TYPE_GTYPE:
            return self.get_gtype()
        if gtype == TYPE_VARIANT:
            # get_variant was missing annotations
            # https://gitlab.gnome.org/GNOME/glib/merge_requests/492
            return self.dup_variant()
        try:
            return _gi._gvalue_get(self)
        except TypeError:
            if gtype == TYPE_INVALID:
                return None
            raise

    def __repr__(self) -> str:
        return f"<Value ({self.__g_type.name}) {self.get_value()}>"


Value = override(Value)
__all__.append("Value")


def type_from_name(name: str) -> GType:
    type_ = GObjectModule.type_from_name(name)
    if type_ == TYPE_INVALID:
        raise RuntimeError(f"unknown type name: {name}")
    return type_


__all__.append("type_from_name")


def type_parent(type_: GType | Object) -> GType:
    parent = GObjectModule.type_parent(type_)
    if parent == TYPE_INVALID:
        raise RuntimeError("no parent for type")
    return parent


__all__.append("type_parent")


def _validate_type_for_signal_method(type_: GType | Object) -> None:
    if hasattr(type_, "__gtype__"):
        type_ = type_.__gtype__
    if not type_.is_instantiatable() and not type_.is_interface():
        raise TypeError(f"type must be instantiable or an interface, got {type_}")


def signal_list_ids(type_: GType | Object) -> tuple[int, ...]:
    _validate_type_for_signal_method(type_)
    return GObjectModule.signal_list_ids(type_)


__all__.append("signal_list_ids")


def signal_list_names(type_: GType | Object) -> tuple[str, ...]:
    ids = signal_list_ids(type_)
    return tuple(GObjectModule.signal_name(i) for i in ids)


__all__.append("signal_list_names")


def signal_lookup(name: str, type_: GType | Object) -> int:
    _validate_type_for_signal_method(type_)
    return GObjectModule.signal_lookup(name, type_)


__all__.append("signal_lookup")


SignalQuery = namedtuple(
    "SignalQuery",
    [
        "signal_id",
        "signal_name",
        "itype",
        "signal_flags",
        "return_type",
        # n_params',
        "param_types",
    ],
)


def signal_query(
    id_or_name: int | str, type_: GType | Object | None = None
) -> SignalQuery | None:
    if isinstance(id_or_name, str):
        assert type_ is not None, "type_ is required when looking up signal by name"
        signal_id = signal_lookup(id_or_name, type_)
    else:
        signal_id = id_or_name

    res = GObjectModule.signal_query(signal_id)
    assert res is not None

    if res.signal_id == 0:
        return None

    # Return a named tuple to allows indexing which is compatible with the
    # static bindings along with field like access of the gi struct.
    # Note however that the n_params was not returned from the static bindings
    # so we must skip over it.
    return SignalQuery(
        res.signal_id,
        res.signal_name,
        res.itype,
        res.signal_flags,
        res.return_type,
        tuple(res.param_types),
    )


__all__.append("signal_query")


class _HandlerBlockManager:
    def __init__(self, obj: Object, handler_id: int):
        self.obj = obj
        self.handler_id = handler_id

    def __enter__(self) -> None:
        pass

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        GObjectModule.signal_handler_unblock(self.obj, self.handler_id)


def signal_handler_block(obj: Object, handler_id: int) -> typing.ContextManager[None]:
    """Blocks the signal handler from being invoked until
    handler_unblock() is called.

    :param GObject.Object obj:
        Object instance to block handlers for.
    :param int handler_id:
        Id of signal to block.
    :returns:
        A context manager which optionally can be used to
        automatically unblock the handler:

    .. code-block:: python

        with GObject.signal_handler_block(obj, id):
            pass
    """
    GObjectModule.signal_handler_block(obj, handler_id)
    return _HandlerBlockManager(obj, handler_id)


__all__.append("signal_handler_block")


def signal_parse_name(
    detailed_signal: str, itype: GType | Object, force_detail_quark: bool
) -> tuple[int, int]:
    """Parse a detailed signal name into (signal_id, detail).

    :param str detailed_signal:
        Signal name which can include detail.
        For example: "notify:prop_name"
    :returns:
        Tuple of (signal_id, detail)
    :raises ValueError:
        If the given signal is unknown.
    """
    res, signal_id, detail = GObjectModule.signal_parse_name(
        detailed_signal, itype, force_detail_quark
    )
    if res:
        return signal_id, detail
    raise ValueError(f"{itype}: unknown signal name: {detailed_signal}")


__all__.append("signal_parse_name")


def remove_emission_hook(obj: Object, detailed_signal: str, hook_id: int) -> None:
    signal_id, _detail = signal_parse_name(detailed_signal, obj, True)
    GObjectModule.signal_remove_emission_hook(signal_id, hook_id)


__all__.append("remove_emission_hook")


# GObject accumulators with pure Python implementations
# These return a tuple of (continue_emission, accumulation_result)


def signal_accumulator_first_wins(ihint, return_accu, handler_return, user_data=None):
    # Stop emission but return the result of the last handler
    return (False, handler_return)


__all__.append("signal_accumulator_first_wins")


def signal_accumulator_true_handled(ihint, return_accu, handler_return, user_data=None):
    # Stop emission if the last handler returns True
    return (not handler_return, handler_return)


__all__.append("signal_accumulator_true_handled")


# Statically bound signal functions which need to clobber GI (for now)

add_emission_hook = _gi.add_emission_hook
signal_new = _gi.signal_new

__all__ += ["add_emission_hook", "signal_new"]


class _FreezeNotifyManager:
    def __init__(self, obj: Object):
        self.obj = obj

    def __enter__(self) -> None:
        pass

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.obj.thaw_notify()


def _signalmethod(func):
    # Function wrapper for signal functions used as instance methods.
    # This is needed when the signal functions come directly from GI.
    # (they are not already wrapped)
    @functools.wraps(func)
    def meth(*args, **kwargs):
        return func(*args, **kwargs)

    return meth


class Object(GObjectModule.Object):
    def _unsupported_method(self, *args, **kargs):
        raise RuntimeError("This method is currently unsupported.")

    def _unsupported_data_method(self, *args, **kargs):
        raise RuntimeError(
            "Data access methods are unsupported. Use normal Python attributes instead"
        )

    # Generic data methods are not needed in python as it can be handled
    # with standard attribute access: https://bugzilla.gnome.org/show_bug.cgi?id=641944
    get_data = _unsupported_data_method
    get_qdata = _unsupported_data_method
    set_data = _unsupported_data_method
    steal_data = _unsupported_data_method
    steal_qdata = _unsupported_data_method
    replace_data = _unsupported_data_method
    replace_qdata = _unsupported_data_method

    # The following methods as unsupported until we verify
    # they work as gi methods.
    bind_property_full = _unsupported_method
    compat_control = _unsupported_method
    interface_find_property = _unsupported_method
    interface_install_property = _unsupported_method
    interface_list_properties = _unsupported_method
    notify_by_pspec = _unsupported_method
    watch_closure = _unsupported_method

    # Make all reference management methods private but still accessible.
    def _ref(self):
        """Deprecated, do not explicitly reference GObjects."""
        warnings.warn(self._ref.__doc__, PyGIDeprecationWarning, stacklevel=2)
        return GObjectModule.Object.ref(self)

    def _ref_sink(self):
        """Deprecated, do not explicitly reference GObjects."""
        warnings.warn(self._ref_sink.__doc__, PyGIDeprecationWarning, stacklevel=2)
        return GObjectModule.Object.ref_sink(self)

    def _unref(self):
        """Deprecated, do not explicitly reference GObjects."""
        warnings.warn(self._unref.__doc__, PyGIDeprecationWarning, stacklevel=2)
        return GObjectModule.Object.unref(self)

    def _force_floating(self):
        """Deprecated, do not explicitly float GObjects."""
        warnings.warn(
            self._force_floating.__doc__, PyGIDeprecationWarning, stacklevel=2
        )
        return GObjectModule.Object.force_floating(self)

    ref = _unsupported_method
    ref_sink = _unsupported_method
    unref = _unsupported_method
    force_floating = _unsupported_method

    # The following methods are static APIs which need to leap frog the
    # gi methods until we verify the gi methods can replace them.
    get_property = _gi.GObject.get_property
    get_properties = _gi.GObject.get_properties
    set_property = _gi.GObject.set_property
    set_properties = _gi.GObject.set_properties
    bind_property = _gi.GObject.bind_property
    connect_object = _gi.GObject.connect_object
    connect_object_after = _gi.GObject.connect_object_after
    disconnect_by_func = _gi.GObject.disconnect_by_func
    handler_block_by_func = _gi.GObject.handler_block_by_func
    handler_unblock_by_func = _gi.GObject.handler_unblock_by_func
    emit = _gi.GObject.emit
    chain = _gi.GObject.chain
    weak_ref = _gi.GObject.weak_ref
    __copy__ = _gi.GObject.__copy__
    __deepcopy__ = _gi.GObject.__deepcopy__

    def freeze_notify(self) -> typing.ContextManager[None]:
        """Freezes the object's property-changed notification queue.

        :returns:
            A context manager which optionally can be used to
            automatically thaw notifications.

        This will freeze the object so that "notify" signals are blocked until
        the thaw_notify() method is called.

        .. code-block:: python

            with obj.freeze_notify():
                pass
        """
        super().freeze_notify()
        return _FreezeNotifyManager(self)

    @functools.wraps(_gi.GObject.connect)
    def connect(
        self,
        detailed_signal: str,
        handler: typing.Callable[[Object, ...], typing.Any],
        *args: typing.Any,
        weak: bool = False,
    ) -> int:
        if weak:
            return self.__connect_method(detailed_signal, handler, *args)
        return _gi.GObject.connect(self, detailed_signal, handler, *args)

    @functools.wraps(_gi.GObject.connect_after)
    def connect_after(
        self,
        detailed_signal: str,
        handler: typing.Callable[[Object, ...], typing.Any],
        *args: typing.Any,
        weak: bool = False,
    ) -> int:
        if weak:
            return self.__connect_method(
                detailed_signal,
                handler,
                *args,
                after=True,
            )
        return _gi.GObject.connect_after(self, detailed_signal, handler, *args)

    def __connect_method(
        self,
        detailed_signal: str,
        handler: typing.Callable[[Object, ...], typing.Any],
        *args: typing.Any,
        after: bool = False,
    ) -> int | None:
        try:
            object = handler.__self__
            func = handler.__func__
        except AttributeError:
            raise TypeError(
                f"Expected an instance method as handler, got a {type(handler)}"
            )

        n_extra_args = len(args)

        @functools.wraps(func)
        def new_handler(instance, *args):
            head = args[: -(n_extra_args + 1)]
            object = args[-(n_extra_args + 1)]
            tail = args[-n_extra_args:] if n_extra_args > 0 else []
            return func(object, instance, *head, *tail)

        return self.connect_full(
            detailed_signal,
            new_handler,
            *args,
            object=object,
            swapped=False,
            after=after,
        )

    def connect_data(
        self,
        detailed_signal: str,
        handler: typing.Callable,
        *data: typing.Any,
        connect_flags: ConnectFlags = 0,
    ) -> int:
        """Connect a callback to the given signal with optional user data.

        :param str detailed_signal:
            A detailed signal to connect to.
        :param callable handler:
            Callback handler to connect to the signal.
        :param *data:
            Variable data which is passed through to the signal handler.
        :param GObject.ConnectFlags connect_flags:
            Flags used for connection options.
        :returns:
            A signal id which can be used with disconnect.
        """
        if connect_flags & GObjectModule.ConnectFlags.AFTER:
            connect_func = _gi.GObject.connect_after
        else:
            connect_func = _gi.GObject.connect

        if connect_flags & GObjectModule.ConnectFlags.SWAPPED:
            if len(data) != 1:
                raise ValueError(
                    "Using GObject.ConnectFlags.SWAPPED requires exactly "
                    "one argument for user data, got: %s" % [data]
                )

            def new_handler(obj, *args):
                # Swap obj with the last element in args which will be the user
                # data passed to the connect function.
                args = list(args)
                swap = args.pop()
                args = [*args, obj]
                return handler(swap, *args)
        else:
            new_handler = handler

        return connect_func(self, detailed_signal, new_handler, *data)

    def connect_method(
        self,
        detailed_signal: str,
        handler: typing.Callable,
        *args: typing.Any,
    ) -> int:
        """Connect an instance method callback to the given signal.
        The signal is automatically disconnected when the method's instance
        is destroyed. Note that only methods of GObject objects are accepted.

        :param str detailed_signal:
            A detailed signal to connect to.
        :param callable handler:
            Callback handler to connect to the signal.
        :param *args:
            Extra args which are passed through to the signal handler.
        :returns:
            A signal id which can be used with disconnect.
        """
        try:
            obj = handler.__self__
            func = handler.__func__
        except AttributeError:
            raise TypeError(
                f"Expected an instance method as handler, got a {type(handler)}"
            )
        return self.connect_full(detailed_signal, func, *args, object=obj, swapped=True)

    #
    # Aliases
    #

    handler_block = signal_handler_block
    handler_unblock = _signalmethod(GObjectModule.signal_handler_unblock)
    disconnect = _signalmethod(GObjectModule.signal_handler_disconnect)
    handler_disconnect = _signalmethod(GObjectModule.signal_handler_disconnect)
    handler_is_connected = _signalmethod(GObjectModule.signal_handler_is_connected)
    stop_emission_by_name = _signalmethod(GObjectModule.signal_stop_emission_by_name)

    #
    # Deprecated Methods
    #

    def stop_emission(self, detailed_signal: str) -> None:
        """Deprecated, please use stop_emission_by_name."""
        warnings.warn(self.stop_emission.__doc__, PyGIDeprecationWarning, stacklevel=2)
        self.stop_emission_by_name(detailed_signal)

    emit_stop_by_name = stop_emission


Object = override(Object)
GObject = Object
__all__ += ["GObject", "Object"]


class Binding(GObjectModule.Binding):
    def __call__(self):
        warnings.warn(
            "Using parentheses (binding()) to retrieve the Binding object is no "
            'longer needed because the binding is returned directly from "bind_property.',
            PyGIDeprecationWarning,
            stacklevel=2,
        )
        return self


Binding = override(Binding)
__all__.append("Binding")


Property = propertyhelper.Property
Signal = signalhelper.Signal
SignalOverride = signalhelper.SignalOverride
# Deprecated naming "property" available for backwards compatibility.
# Keep this at the end of the file to avoid clobbering the builtin.
property = Property
deprecated_attr("GObject", "property", "GObject.Property")
__all__ += ["Property", "Signal", "SignalOverride", "property"]


@override
class ParamSpec(GObjectModule.ParamSpec):
    @property
    def nick(self) -> str:
        return self._nick

    @nick.setter
    def nick(self, nick: str) -> None:
        self._nick = nick

    @property
    def blurb(self) -> str:
        return self._blurb

    @blurb.setter
    def blurb(self, blurb: str) -> None:
        self._blurb = blurb


GParamSpec = ParamSpec
deprecated_attr("GObject", "GParamSpec", "GObject.ParamSpec")
__all__ += ["GParamSpec", "ParamSpec"]


@override
class ParamSpecEnum(GObjectModule.ParamSpecEnum):
    @property
    def enum_class(self):
        gtype = super().enum_class.g_type_class.g_type
        if pytype := gtype.pytype:
            return pytype
        return _gi.enum_add(None, gtype.name, gtype, None)


__all__.append("ParamSpecEnum")


@override
class ParamSpecFlags(GObjectModule.ParamSpecFlags):
    @property
    def flags_class(self):
        gtype = super().flags_class.g_type_class.g_type
        if pytype := gtype.pytype:
            return pytype
        return _gi.flags_add(None, gtype.name, gtype, None)


__all__.append("ParamSpecFlags")


class Float(float):
    """A wrapper to force conversion to G_TYPE_FLOAT instead of G_TYPE_DOUBLE when
    used in GValue APIs.
    """

    __gtype__ = TYPE_FLOAT


__all__.append("Float")
