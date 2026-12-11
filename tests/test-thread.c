#include "test-thread.h"

enum {
    /* methods */
    SIGNAL_EMIT_SIGNAL,
    SIGNAL_FROM_THREAD,
    LAST_SIGNAL
};

static guint test_thread_signals[LAST_SIGNAL] = { 0 };

typedef enum { TEST_THREAD_A, TEST_THREAD_B } ThreadEnumType;

static GType
test_thread_enum_get_type (void)
{
    static GType enum_type = 0;
    static GEnumValue enum_values[] = {
        { TEST_THREAD_A, "TEST_THREAD_A", "a as in apple" },
        { 0, NULL, NULL },
    };

    if (!enum_type) {
        enum_type = g_enum_register_static ("TestThreadEnum", enum_values);
    }
    return enum_type;
}

typedef struct _TestThreadPrivate TestThreadPrivate;
struct _TestThreadPrivate {
    GThread *thread;
};

G_DEFINE_TYPE_WITH_PRIVATE (TestThread, test_thread, G_TYPE_OBJECT);

static G_NORETURN void
other_thread_cb (TestThread *self)
{
    g_signal_emit_by_name (self, "from-thread", 0, NULL);
    g_thread_exit (0);
}

static void
test_thread_emit_signal (TestThread *self)
{
    TestThreadPrivate *priv = test_thread_get_instance_private (self);
    priv->thread = g_thread_new ("t", (GThreadFunc)other_thread_cb, self);
}

static void
test_thread_set_property (GObject *object, guint property_id,
                          const GValue *value, GParamSpec *pspec)
{
    if (property_id != 1) {
        G_OBJECT_WARN_INVALID_PROPERTY_ID (object, property_id, pspec);
        return;
    }
    if (g_value_get_boolean (value))
        g_thread_join (
            g_thread_new ("setter", (GThreadFunc)other_thread_cb, object));
}

static void
test_thread_init (TestThread *self)
{
}

static void
test_thread_class_init (TestThreadClass *klass)
{
    GObjectClass *object_class = G_OBJECT_CLASS (klass);
    object_class->set_property = test_thread_set_property;
    g_object_class_install_property (
        object_class, 1,
        g_param_spec_boolean ("emit-and-wait", NULL, NULL, FALSE,
                              G_PARAM_WRITABLE));

    test_thread_signals[SIGNAL_EMIT_SIGNAL] = g_signal_new (
        "emit-signal", G_TYPE_FROM_CLASS (klass), G_SIGNAL_RUN_LAST,
        G_STRUCT_OFFSET (TestThreadClass, emit_signal), NULL, NULL,
        g_cclosure_marshal_VOID__VOID, G_TYPE_NONE, 0);
    test_thread_signals[SIGNAL_FROM_THREAD] = g_signal_new (
        "from-thread", G_TYPE_FROM_CLASS (klass), G_SIGNAL_RUN_LAST,
        G_STRUCT_OFFSET (TestThreadClass, from_thread), NULL, NULL,
        g_cclosure_marshal_VOID__BOXED, G_TYPE_NONE, 1,
        test_thread_enum_get_type ());

    klass->emit_signal = test_thread_emit_signal;
}
