# scheduler — a shuttle for time-based tasks

One platform cron, not one cron per task. The cron prompt is a **fixed thin pointer**: pull, then read the canonical timetable. The timetable itself lives entirely in `dispatcher-prompt.md`; this directory holds the shuttle prompt, the launcher glue, and the node adapter. Task bodies stay where they already live — referenced in place, never copied.

Adding, moving, or retiring a task = edit the canonical file and push. The next wake-up pulls it and the new timetable takes effect; the platform cron never changes.

## The idea

A cron wake-up hands the agent a prompt and no history. Instead of registering one cron per task, register **one** cron at a fixed minute of every hour. The waking session reads a timetable and runs whatever is due. The agent becomes a shuttle: same vehicle, different stops.

Three consequences worth knowing before deploying:

- Adding or moving a task touches one file, not the platform.
- A wake-up with nothing due costs one message and exits.
- A missed wake-up is truly missed; an overlapping one truly runs twice. There is no queue.

## Tasks

One row per task: when it comes due, who runs it, where its canonical body lives, the directory to run it from, and how it delivers.

| Task ID | Due (hour) | Mode | Canonical path | Working directory | Delivery |
|---|---|---|---|---|---|
| `science-daily` | daily `06` | worker | `{{WORKSPACE}}/lab/tasks/science_daily.md` | `{{WORKSPACE}}` | email |
| `port-cleaner` | daily `07` | session | `{{WORKSPACE}}/lab/_toolkit/scheduled/port_cleaner.py` | `{{WORKSPACE}}/lab/_toolkit` | report |

`worker` = a background worker owns the run; `session` = the shuttle does the work itself in the waking session. Port cleanup keeps a fixed order — dry run → review what it would move or delete → live run → report — and the dry run is not optional. `--source`, `--port`, and any `--exclude-dirs` are node-specific; `--help` lists the flags.

## Prerequisites

- A platform whose cron accepts a free-text prompt and wakes a fresh session each time.
- The workspace path is known to the deployment.
- For the science briefing: `lab/_toolkit/utils/keys.json` filled in with a working sender. Port cleanup needs nothing beyond the repo.
- Optional: a headless agent command that can run unattended (`WORKER` in `env.sh`). A node without one runs worker tasks in the shuttle session instead — see *Deploy*.

## Deploy in three steps

1. Write `env.sh` in this directory. It is gitignored on purpose — node-specific values never belong in the repo.

   ```sh
   NODE="<node name>"
   PROXY_BOOT="<command that brings a proxy up; leave empty if the node has direct egress>"
   PROXY_EXPORT="<export statement for that proxy; leave empty likewise>"
   WORKER="<headless agent command>"   # empty = no worker; worker tasks then run in the shuttle session itself
   ```

2. Create the platform cron: expression `11 * * * *`, in the node's own timezone, and use the **thin pointer** prompt below. It is pasted once and never edited again; `{{WORKSPACE}}` is the only substitution.

   ```text
   You are the shuttle dispatcher, woken at minute 11 of every hour with no history. This node's workspace root = {{WORKSPACE}}.
   1. cd {{WORKSPACE}} && git pull --ff-only to load the current timetable. If the pull fails, retry once with the PROXY_EXPORT variables when this node needs them; if it still fails, continue on the local copy and report the original error text.
   2. Read {{WORKSPACE}}/lab/scheduler/dispatcher-prompt.md, resolve every {{WORKSPACE}} in it to the root above, and follow the instructions between BEGIN and END exactly.
   ```

3. Smoke test: trigger once and confirm the chain pull → read timetable → dispatch → report. On an hour with nothing due, expect a single alive line.

## Maintenance

- Change the timetable: edit `dispatcher-prompt.md`, commit, push. The next wake-up pulls it, so the platform cron is never touched.
- Change a task's content: edit the canonical location listed in the table above. This directory stays untouched.
- Worker credentials: the worker command needs its harness deployed and its credentials configured node-side. When they are missing, `launch.sh` reports that the process was not detected rather than pretending a run started.
- Worker sandbox: on a node with no sandbox backend (bubblewrap or Landlock), the harness's default write mode makes the worker's shell calls fail, and a headless session has no approval channel to fall back on. Inject `env DSH_PERMISSION_MODE=danger-full-access` ahead of the worker command.
- Failure semantics: nothing is idempotent by design. A missed wake-up means a missed task; a duplicate wake-up means a duplicate run. If a task ever becomes one where a duplicate costs money or sends a second message, add an idempotency check to that task alone — never globally.
