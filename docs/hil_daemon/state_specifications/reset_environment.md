# State 8: `ResetEnvironment`

## 1. Purpose

`ResetEnvironment` concludes the active job cycle by closing job-level logging and recursively deleting the ephemeral workspace so the edge node returns to a clean, deterministic state before polling for the next job.

---

## 2. Entry Preconditions

- `Upload` returned `SUCCESS` (confirming that test results have been safely delivered to the SSOT Proxy).
- The ephemeral workspace at `WORKSPACE_DIR` still exists from the completed job cycle.

---

## 3. Responsibilities

1. Emit a teardown start notice to **Host / Process Output** referencing `context.current_job_id`.
2. Finalize any open job logging resources cleanly prior to workspace deletion.
3. Execute any target-specific hardware reset procedure if defined by the target implementation (optional hook; see note below).
4. Invoke `context.workspace.cleanup()` to recursively remove `WORKSPACE_DIR` and all job files, logs, extracted payloads, and archives.
5. On success, emit teardown completion to host output and return `SUCCESS`.
6. On any failure during cleanup or reset, emit a loud fatal diagnostic with full error details to host output and return `FAIL`.

---

## 4. Observability

- **Host / Process Output:** MUST emit teardown start, workspace deletion confirmation, readiness for the next job, or—on failure—loud fatal diagnostics.
- **Structured Per-Job Log:** Finalizes logging before deleting the workspace; the uploaded copy already resides in the SSOT.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | The ephemeral workspace directory at `WORKSPACE_DIR` no longer exists; no job artifacts remain on disk, and the daemon is ready to return to `PollJobs` with a fresh `JobContext`. |
| `FAIL` | Ephemeral workspace deletion or reset failed; triggers immediate unrouted **Critical Crash**. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Reset["ResetEnvironment"]
    Poll["PollJobs (Fresh JobContext)"]
    Crash(("Critical Crash (Halt)"))

    Reset -->|"SUCCESS"| Poll
    Reset -->|"FAIL (Unrouted)"| Crash
```

| Returned Status | Next State / Action |
| :--- | :--- |
| `SUCCESS` | [PollJobs](/docs/hil_daemon/state_specifications/poll_jobs.md) |
| `FAIL` | **Critical Crash** (unrouted transition → immediate non-zero process termination) |

