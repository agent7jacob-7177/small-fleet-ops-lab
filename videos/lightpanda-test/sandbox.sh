#!/bin/bash
# Hermes in a sandbox: read-only system, empty home, no keys, no sudo. Only the test homes are writable.
# agent.py sets BIN_DIR (the folder with lightpanda) and HOMES. The paths fit a default Hermes install.
REAL_HOME=${REAL_HOME:-$(getent passwd "$(id -u)" | cut -d: -f6)}
: "${BIN_DIR:?}" "${HOMES:?}"
exec bwrap --ro-bind /usr /usr --ro-bind /etc /etc --ro-bind /run/systemd/resolve /run/systemd/resolve \
  --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/sbin /sbin \
  --proc /proc --dev /dev --tmpfs /tmp --tmpfs /dev/shm --tmpfs /home \
  --ro-bind $REAL_HOME/.hermes/hermes-agent $REAL_HOME/.hermes/hermes-agent --ro-bind $REAL_HOME/.hermes/tools $REAL_HOME/.hermes/tools \
  --ro-bind $REAL_HOME/.hermes/installs $REAL_HOME/.hermes/installs \
  --ro-bind $REAL_HOME/.cache/ms-playwright $REAL_HOME/.cache/ms-playwright \
  --ro-bind $BIN_DIR $BIN_DIR --bind $HOMES $HOMES \
  --unshare-pid --unshare-ipc --unshare-uts --die-with-parent --new-session --chdir $HOMES \
  $REAL_HOME/.hermes/hermes-agent/.hermes/bin/hermes "$@"
