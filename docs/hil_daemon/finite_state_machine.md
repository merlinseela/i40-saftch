# HiLDaemon Finite State Machine (FSM)

## 1. Overview

The entire operational lifecycle of the i40-SAFTCH HiLDaemon is governed by a deterministic, single-threaded **Finite State Machine (FSM)** consisting of **8 discrete lifecycle states** and **4 routing statuses**.

A central FSM Orchestrator executes one state at a time and resolves the next state strictly through an explicit transition table mapping `(CurrentState, ReturnedStatus)` to `NextState`.

---

## 2. Routing Status Enumeration

Every lifecycle state MUST return exactly one of the following four routing statuses upon completing its execution step:

| Status | Normative Meaning |
| :--- | :--- |
| `SUCCESS` | The state completed its contract and postconditions cleanly. |
| `FAIL` | The state encountered an error preventing completion of its nominal postconditions. Depending on the transition table, `FAIL` either routes to retry/diagnostic preservation or triggers an unrouted critical crash. |
| `RETRY` | The state encountered a recoverable failure and requests immediate re-entry into the same state after applying its configured backoff delay. |

>[!NOTE]
>
> RETRY is currently seen as an indefinite looping-result, meaning for now it will always retry to execute the state instead of crashing if something goes wrong.

---

## 3. State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> PollJobs

    %% 1. PollJobs
    PollJobs --> InitializeEnvironment : SUCCESS
    PollJobs --> PollJobs : RETRY

    %% 2. InitializeEnvironment
    InitializeEnvironment --> Download : SUCCESS
    InitializeEnvironment --> [*] : FAIL (Critical Crash)

    %% 3. Download
    Download --> Unpack : SUCCESS
    Download --> Pack : FAIL

    %% 4. Unpack
    Unpack --> TestExecution : SUCCESS
    Unpack --> Pack : FAIL

    %% 5. TestExecution
    TestExecution --> Pack : SUCCESS / FAIL

    %% 6. Pack
    Pack --> Upload : SUCCESS
    Pack --> [*] : FAIL (Critical Crash)

    %% 7. Upload
    Upload --> ResetEnvironment : SUCCESS
    Upload --> Upload : RETRY

    %% 8. ResetEnvironment
    ResetEnvironment --> PollJobs : SUCCESS
    ResetEnvironment --> [*] : FAIL (Critical Crash)
```

---

## 4. Authoritative Transition Routing Table

Implementations MUST conform to the following transition table. Any `(CurrentState, ReturnedStatus)` pair **not** mapped to a next state is an **unrouted transition** and MUST trigger immediate loud process termination.

| Current State | Returned Status | Next State / Action | Notes |
| :--- | :--- | :--- | :--- |
| `PollJobs` | `SUCCESS` | `InitializeEnvironment` | Active job ID acquired and stored in `JobContext`. |
| `PollJobs` | `RETRY` | `PollJobs` | Waits `REST_RETRY_TIME` before next poll. |
| `InitializeEnvironment` | `SUCCESS` | `Download` | Clean workspace and verified job logger ready. |
| `InitializeEnvironment` | `FAIL` | **Critical Crash (Terminate)** | Unrouted, local workspace/logger cannot be trusted. |
| `Download` | `SUCCESS` | `Unpack` | Job artifact archive saved to workspace. |
| `Download` | `FAIL` | `Pack` | Failure logged; routes to packaging so SSOT receives diagnostics. |
| `Unpack` | `SUCCESS` | `TestExecution` | Job package extracted into workspace payload directory. |
| `Unpack` | `FAIL` | `Pack` | Failure logged; routes to packaging so SSOT receives diagnostics. |
| `TestExecution` | `SUCCESS` | `Pack` | Test completed without unhandled executor crash. |
| `TestExecution` | `FAIL` | `Pack` | Unhandled test failure logged; results still packaged and uploaded. |
| `Pack` | `SUCCESS` | `Upload` | Result archive created containing job log and optional artifacts. |
| `Pack` | `FAIL` | **Critical Crash (Terminate)** | Unrouted, local archiving fault indicates broken storage or environment. |
| `Upload` | `SUCCESS` | `ResetEnvironment` | Result archive accepted by SSOT Proxy. |
| `Upload` | `RETRY` | `Upload` | Waits `REST_RETRY_TIME` and retries indefinitely. |
| `ResetEnvironment` | `SUCCESS` | `PollJobs` | Ephemeral workspace deleted; ready for a fresh cycle. |
| `ResetEnvironment` | `FAIL` | **Critical Crash (Terminate)** | Unrouted, failure to clean workspace risks cross-job contamination. |

---

## 5. Orchestration Loop & Context Lifecycle

The FSM Orchestrator MUST enforce the following runtime rules:

1. **Initial State:** On startup, the orchestrator MUST enter `PollJobs` as its initial state.
2. **Fresh Job Context Boundary:** Whenever the active state is `PollJobs`, the orchestrator MUST instantiate a brand-new `JobContext` (loading configuration and initializing fresh service handles) before executing `PollJobs`. Prior job identifiers, log references, and transient context fields MUST NOT survive across cycles.
3. **Unrouted Transition Enforcement:** If looking up `(CurrentState, ReturnedStatus)` in the transition table fails, the orchestrator MUST emit a clear fatal diagnostic identifying both the state and the returned status to host process output and immediately exit with a non-zero exit code.
4. **Graceful Operator Shutdown:** The orchestrator SHOULD catch explicit operator termination signals (e.g., interactive interrupt) and log a clean shutdown notice before exiting.

---

## 6. End-to-End Job Cycle Flow

```mermaid
sequenceDiagram
    participant Orch as FSM Orchestrator
    participant Poll as PollJobs
    participant Init as InitializeEnvironment
    participant DL as Download / Unpack / TestExecution
    participant Pack as Pack
    participant Up as Upload
    participant Reset as ResetEnvironment
    participant SSOT as SSOT Proxy

    Orch->>Poll: Fresh JobContext
    Poll->>SSOT: Request next pending job
    SSOT-->>Poll: Job ID
    Poll-->>Orch: SUCCESS

    Orch->>Init: execute(JobContext)
    Init-->>Orch: SUCCESS (Workspace & Logger ready)

    Orch->>DL: Download -> Unpack -> TestExecution
    alt Nominal Execution
        DL->>SSOT: Fetch job archive
        DL-->>Orch: SUCCESS through TestExecution
    else Job-Level Failure (Download, Unpack, or TestExecution)
        DL-->>Orch: FAIL (Diagnostics written to structured job log)
    end

    Orch->>Pack: execute(JobContext)
    Pack-->>Orch: SUCCESS (Result archive created)

    loop
        Orch->>Up: execute(JobContext)
        Up->>SSOT: Upload result archive
        alt Upload Failed
            Up-->>Orch: RETRY (after REST_RETRY_TIME)
        else Upload Accepted
            Up-->>Orch: SUCCESS
        end
    end

    Orch->>Reset: execute(JobContext)
    Reset-->>Orch: SUCCESS (Workspace deleted)
```