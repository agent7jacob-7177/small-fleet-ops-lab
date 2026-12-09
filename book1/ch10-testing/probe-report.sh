#!/bin/bash
# Run on node3.
# probe-report.sh LOG
# Summarise a log written by write-probe.sh: the attempts, the longest
# time between two writes that worked, and the servers that took them.
awk '
function ms(t,  p) {
  split(t, p, ":")
  return int(((p[1] * 60 + p[2]) * 60 + p[3]) * 1000 + 0.5)
}
{ n++ }
$2 == "ok" {
  ok++
  if (last != "" && ms($1) - ms(last) > worst) {
    worst = ms($1) - ms(last); from = last; to = $1
  }
  last = $1
  if ($3 != server) { servers = servers " " $3; server = $3 }
}
END {
  printf "attempts: %d, ok: %d, failed: %d\n", n, ok, n - ok
  printf "longest gap: %d ms, from %s to %s\n", worst, from, to
  print "servers:" servers
}' "$1"
