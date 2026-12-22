/* Small add-on for linphone-daemon: when the file $SNAP_DIR/want appears, it saves
   one picture of the caller's video as $SNAP_DIR/view.jpg, or creates $SNAP_DIR/none if there is no video. Loaded with LD_PRELOAD. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

extern void *linphone_core_get_current_call(void *core);
extern int linphone_call_take_video_snapshot(void *call, const char *file);

void linphone_core_iterate(void *core) {
    static void (*real)(void *);
    static char want[300], view[300], none[300];
    if (!real) {
        const char *d = getenv("SNAP_DIR");
        real = (void (*)(void *))dlsym(RTLD_NEXT, "linphone_core_iterate");
        if (d) {
            snprintf(want, sizeof want, "%s/want", d);
            snprintf(view, sizeof view, "%s/view.jpg", d);
            snprintf(none, sizeof none, "%s/none", d);
        }
    }
    real(core);
    if (want[0] && unlink(want) == 0) {
        void *call = linphone_core_get_current_call(core);
        if (!call || linphone_call_take_video_snapshot(call, view) != 0) {
            FILE *f = fopen(none, "w");
            if (f) fclose(f);
        }
    }
}
