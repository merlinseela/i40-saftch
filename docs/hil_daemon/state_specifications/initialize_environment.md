# State 2: `InitializeEnvironment`

## 1. Purpose

`InitializeEnvironment` establishes a clean, deterministic, isolated local sandbox for the newly acquired job and verifies that structured per-job logging is operational before any external artifacts are downloaded.

---

## 2. Entry Preconditions

- `PollJobs` returned `SUCCESS`.
- `context.current_job_id` is populated with a non-empty job identifier.
- `context.workspace` and `context.logger` are bound to `WORKSPACE_DIR`.

---

## 3. Responsibilities

1. Emit an operational status message to **Host / Process Output** identifying the active job being initialized.
2. Invoke `context.workspace.initialize()` to wipe any leftover files from prior interrupted runs and create a clean workspace root directory at `WORKSPACE_DIR`.
3. Write an initial `INFO` entry via `context.logger` confirming that environment initialization succeeded and actively verifying write access to the Structured Job Log file.
4. Return `SUCCESS` if both workspace initialization and logger verification complete without error; otherwise catch the fault, log full diagnostics to host output, and return `FAIL`.

---

## 4. Observability

- **Host / Process Output:** MUST emit initialization start, workspace creation confirmation, and—on failure—a loud fatal diagnostic including full error details.
- **Structured Per-Job Log:** Creates/initializes the job log file inside the fresh workspace and records the first chronological `INFO` entry for the job.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | A clean, writable ephemeral workspace exists at `WORKSPACE_DIR`, and the Structured Job Log is verified writable. |
| `FAIL` | Local workspace or logging integrity could not be established; triggers immediate unrouted **Critical Crash**. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Init["InitializeEnvironment"]
    DL["Download"]
    Crash(("Critical Crash (Halt)"))

    Init -->|"SUCCESS"| DL
    Init -->|"FAIL (Unrouted)"| Crash
```

| Returned Status | Next State / Action |
| :--- | :--- |
| `SUCCESS` | [Download](/docs/hil_daemon/state_specifications/download.md) |
| `FAIL` | **Critical Crash** (unrouted transition → immediate non-zero process termination) |