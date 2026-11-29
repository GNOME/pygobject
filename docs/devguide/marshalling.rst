Marshalling Between Python and C
================================

PyGObject is written part in Python, and part in C. This can make it hard to find functionality.
This document should give you enough context so you can confidently start working on PyGObject's
marshalling logic.

.. note::

  This document provides the current state as of PyGObject 3.59.0. The bindings are not perfect,
  and contain a lot of history: Python bindings were among the first language bindings.

PyGObject marshals between Python and (C-) libraries exposed via
`GObject Introspection <https://docs.gtk.org/girepository/>`_.

Marshalling happens for ``GValue`` and ``GIArgument`` to/from Python types.
Asynchronous functions are treated special. Marshallers are generally cached (``pygi-cache.h``).

Marshalling happens for all interactions with libraries exposed through PyGObject:

- functions
- instance methods
- callbacks and closures (e.g. for signals)
- struct attributes
- properties and fields
- virtual functions (``do_*``)

Many types in the GLib/GObject ecosystem can be reference-counted.
Some types, like ``char*``, and ``GValue`` can not.
For those types its important we keep track of who owns that data at any point in time.

Ownership
---------

When an introspected function is called with anything more complex than an integer,
the question of ownership arises. Who is responsible for freeing the data after a
function has been called? For this, parameters are annotated with ownership rules (``transfer``).

In the Python to C scenario (``*_from_py``):

* *Transfer Nothing*: The translated data will not be owned by the C function. It is PyGObject's responsibility to free it after it's used.
* *Transfer Everything*: The C function/field will take ownership of that data. PyGObject doesn't have to free it.
* *Transfer Container*: A special case for types like lists, arrays and hash tables. The container structure will be owned
  by the C function, but the data is not. This construct is mostly used for data returned from C (e.g. a temporary array or hash table).
  Put differently: the container will be owned by the callee (same as Transfer Everything), but the elements will be owned by the caller
  (Transfer Nothing).

Translating from C to Python (``*_to_py``) does the opposite:

* *Transfer Everything*: Ownership is transferred to PyGObject. PyGObject has to free it.
* *Transfer Nothing*: Data remains owned by the called function/field. PyGObject should not free it, but may take a reference or copy.
* *Transfer Container*: The containing type (list, array, hash table) is for PyGObject to free. The container contents is not.

Although this sounds good, there's still room for error:

* Containers with transfer mode "container" can have a destroy function associated, which triggers when the container is unreffed.
  There's no way to query if a destroy function is attached.
* For container types it's unknown if unreferencing will properly clear the contained data.

For objects that have the possibility for reference counting (GObject, GArrays, GHashTables, GTypeInstance) PyGObject should use reference counting.
Boxed types have copy/free functions that work in a similar way.
For other types we have to revert to copying memory. This also applies to types like ``char*``, ``char**`` (primitive arrays).

Cleanup
-------

After a call is done, either from Python to C, or from C to python, C variables created during marshalling
need to be cleaned up (see transfer rules above).

There's a few cases where cleanup is needed:

* A call was successful: clean all data that is now owned by PyGObject.
* "In" parameter marshalling fails: clean all data. No call is made, so all data still belongs to PyGObject
  and needs to be freed accordingly.
* Return value or "out" parameter marshalling fails: The call was successful, but we can't deal with the result.
  PyGObject should clean up the "in" and "out" parameters as if the call was successful.
  Already marshalled objects need to be cleaned up as well.

Note that a call that sets a :class:`~gi.repository.GLib.Error` is still a successful call.

Note that the cleanup data is not always the marshalled value, but can contain more information needed to
properly free an object. A good example is closures, and C arrays.

In those cases we need extra data to properly free data (arg data != cleanup data):

* buffers: arg = raw data, cleanup data keeps reference to :class:`PyBuffer`. When *transfer everything*, the buffer is copied.
* Foreign structs: needed to support pycairo types alongside PyGObject.
* C-array: ``arg = GArray->data; cleanup_data = GArray``, so we know the number of elements in the array.
* Closures: ``arg = PyGICClosure->function_ptr``. If a ``destroy_func`` is present we clean up with that,
  otherwise set ``cleanup_data = PyGICClosure`` if scope is ``GI_SCOPE_TYPE_CALL`` (clean up after the call completes).

Collections
-----------

Collection types (``GArray``, ``GPtrArray``, ``GHashTable``, ``GList``, ``GSlist``, and C arrays) have special serializers.

Because those types contain other types, everything from an integer to an object, PyGObject collects the
cleanup data for each element that's part of the collection.

Arrays and hash tables can be reference counted, lists and C arrays can't. For lists and C arrays it's quite evident PyGObject has to
keep track of cleanup data for each element in the list.

The case of arrays and hash tables is a bit more complicated. Currently no ``free_func`` is set, except
for UTF8 and filename types when the ownership type is *transfer everything*.
Other types are freed via ``cleanup_data``, if *transfer nothing* for hash tables,
*transfer nothing/container* for arrays.
This approach is not ideal, since it leaks references for pointer types other than
UTF8 and filenames.

Python objects that support the :class:`PyBuffer` protocol and serialize to a C array
can use an optimized zero-copy path for *transfer nothing/container*.
The Python buffer is directly used, and a reference is helt to the buffer.

NB. Due to historic reasons, there's no guarantee that the introspected library will
use the appropriate ``_ref`` and ``_unref`` functions on arrays and hash tables.

Non-GI Marshallers
------------------

In Python it's possible to create your own types. Those are registered with the GObject type system and can have
properties and signals. Those types are not available as GI data, obviously, so this case is dealt differently.

This applies only to properties and signals.

Properties
----------

Property values are marshalled into ``GValue``s. Since ``GValue`` uses ``GType`` for type information,
the marshalling is slightly simpler.
