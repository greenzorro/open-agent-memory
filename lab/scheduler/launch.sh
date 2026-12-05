#!/bin/sh
# Launcher glue: launch.sh <task-id> — starts a worker-type task in the background.
# The node adapter lives in env.sh (gitignored); the timetable and task pointers live in dispatcher-prompt.md.
# Philosophy: skip whatever is missing and say so — never force a run.

cd "$(dirname "$0")" || exit 1
[ -f env.sh ] || { echo "[launch] env.sh missing: fill it in per README deploy step 1"; exit 1; }
. ./env.sh
[ -n "$WORKER" ] || { echo "[$NODE] $1: no WORKER on this node — the shuttle session runs this task itself (see dispatcher-prompt.md, worker mode); launch.sh only serves nodes that have a worker"; exit 0; }
[ -n "$PROXY_BOOT" ] && sh -c "$PROXY_BOOT" >/dev/null 2>&1
[ -n "$PROXY_EXPORT" ] && eval "$PROXY_EXPORT"
WS="$(cd ../.. && pwd)"

case "$1" in
  science-daily)
    [ -f "$WS/lab/tasks/science_daily.md" ] || { echo "[$NODE] science-daily: canonical body missing, skipped"; exit 0; }
    cd "$WS" || exit 1
    nohup $WORKER "Run the daily science briefing: read lab/tasks/science_daily.md and follow it exactly, producing a plain-text report and sending it with lab/_toolkit/utils/api_email.py" > /tmp/sched-science-daily.log 2>&1 &
    ;;
  *) echo "usage: launch.sh <science-daily>"; exit 1 ;;
esac

sleep 10
BIN="$(echo $WORKER | cut -d' ' -f1)"
if pgrep -f "$BIN" >/dev/null 2>&1; then
  echo "[$NODE] $1: worker launched (log /tmp/sched-$1.log)"
else
  echo "[$NODE] $1: warning — worker process not detected, check /tmp/sched-$1.log"
fi
