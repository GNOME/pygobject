/* -*- Mode: C; c-basic-offset: 4 -*-
 *
 * Copyright (C) 2026  Arjan Molenaar <amolenaar@gnome.org>
 *
 *   pyglog.c: Bridge GLib and Python's logging module
 *
 * This library is free software; you can redistribute it and/or
 * modify it under the terms of the GNU Lesser General Public
 * License as published by the Free Software Foundation; either
 * version 2.1 of the License, or (at your option) any later version.
 *
 * This library is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
 * Lesser General Public License for more details.
 *
 * You should have received a copy of the GNU Lesser General Public
 * License along with this library; if not, see <http://www.gnu.org/licenses/>.
 */

#include "pyglog.h"

static PyObject *
log_field_value_to_py (const GLogField *field)
{
    if (field->length == -1) return PyUnicode_FromString (field->value);

    if (field->length > 0)
        return PyBytes_FromStringAndSize (field->value, field->length);

    return PyUnicode_FromString ("");
}

static GLogWriterOutput
pyg_log_writer_func_wrapper (GLogLevelFlags log_level, const GLogField *fields,
                             size_t n_fields, void *user_data)
{
    PyObject *log_writer = (PyObject *)user_data;
    PyObject *py_fields, *args, *ret;
    GLogWriterOutput output;
    size_t i;
    PyGILState_STATE state;

    state = PyGILState_Ensure ();

    py_fields = PyDict_New ();
    for (i = 0; i < n_fields; i++) {
        PyObject *py_value = log_field_value_to_py (&fields[i]);
        PyDict_SetItemString (py_fields, fields[i].key, py_value);
        Py_DECREF (py_value);
    }

    args = Py_BuildValue ("(iO)", log_level, py_fields);
    ret = PyObject_CallObject (log_writer, args);

    if (PyErr_Occurred ()) PyErr_Print ();

    Py_CLEAR (args);
    Py_CLEAR (py_fields);

    if (ret != NULL && PyObject_IsTrue (ret))
        output = G_LOG_WRITER_HANDLED;
    else
        output = g_log_writer_default (log_level, fields, n_fields, NULL);

    Py_CLEAR (ret);

    PyGILState_Release (state);

    return output;
}

static void
log_writer_destroy (gpointer log_writer)
{
    Py_XDECREF (log_writer);
}

void
pyg_log_set_writer_func (PyObject *log_writer)
{
    g_log_set_writer_func (pyg_log_writer_func_wrapper, Py_NewRef (log_writer),
                           log_writer_destroy);
}
