# State 1: `PollJobs`

## 1. Purpose

`PollJobs` is the entry and idle state of the HiLDaemon. It polls the SSOT Proxy for the next pending test job and initiates a new job lifecycle only when a valid job identifier is acquired.

---

## 2. Entry Preconditions

- The FSM Orchestrator MUST have created a **fresh `JobContext`** immediately before entering `PollJobs`, ensuring `current_job_id` is empty/unset and configuration has been loaded.
- `context.api_client` MUST be initialized with `API_BASE_URL`, `M2M_TOKEN`, and `REST_REQUEST_TIMEOUT`.
- No ephemeral workspace is required to exist at this stage.

---

## 3. Responsibilities

1. Emit an operational status message to **Host / Process Output** indicating that polling has started.
2. Invoke `context.api_client.get_next_job_id()` to query the SSOT Proxy for a pending job.
3. Evaluate the result:
   - **Job Acquired (non-empty job identifier):** Store the returned opaque job identifier into `context.current_job_id`, emit confirmation to host output, and return `SUCCESS`.
   - **No Pending Job (empty / null response):** Emit an idle status message to host output, sleep for `REST_RETRY_TIME`, and return `RETRY`.
   - **API / Network Error:** Emit diagnostic details to host output, sleep for `REST_RETRY_TIME`, and return `RETRY`.

---

## 4. Observability

- **Host / Process Output:** MUST log polling initiation, job acquisition (with job ID), idle intervals, and API/network errors.
- **Structured Per-Job Log:** MUST NOT write to the workspace job log during `PollJobs`, because no job has been claimed and the ephemeral workspace has not yet been initialized.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | `context.current_job_id` holds a valid, non-empty opaque job identifier ready for `InitializeEnvironment`. |
| `FAIL` | `context.current_job_id` remains unset; the daemon has waited `REST_RETRY_TIME`. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Poll["PollJobs"]
    Init["InitializeEnvironment"]

    Poll -->|"SUCCESS"| Init
    Poll -->|"NO_JOB (wait POLL_INTERVAL_SECONDS)"| Poll
    Poll -->|"FAIL (wait REST_RETRY_TIME)"| Poll
```

| Returned Status | Next State |
| :--- | :--- |
| `SUCCESS` | [InitializeEnvironment](/docs/hil_daemon/state_specifications/initialize_environment.md) |
| `FAIL` | `PollJobs` |