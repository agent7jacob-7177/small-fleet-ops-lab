#!/bin/bash
# etcd-probe.sh SECONDS
# Write one key about ten times a second through the local member, then
# report the longest time between two writes that succeeded.
end=$((SECONDS + ${1:-30}))
last=$(date +%s%3N); worst=0; ok=0; failed=0
while [ $SECONDS -lt $end ]; do
  if etcdctl --command-timeout=250ms put probe x >/dev/null 2>&1; then
    now=$(date +%s%3N); ok=$((ok + 1))
    [ $((now - last)) -gt $worst ] && worst=$((now - last))
    last=$now
  else
    failed=$((failed + 1))
  fi
  sleep 0.1
done
echo "writes ok: $ok, failed: $failed, longest gap: $worst ms"
