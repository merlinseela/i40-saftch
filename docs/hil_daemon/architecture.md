# HiLDaemon Architecture

> [!IMPORTANT]
> Concrete runtime choices, target toolchains, and board-specific procedures are intentionally excluded from this specification and belong in target-specific documentation.

---

## 1. System Context & Deployment Boundary

The HiLDaemon executes directly on, or coupled to, a physical edge hardware target (the Device Under Test or its local host controller). It bridges the physical hardware testbench and the SSOT Proxy without exposing any inbound network services on the edge device.

```mermaid
flowchart LR
    subgraph Cloud["SSOT Infrastructure"]
        SSOT["SSOT Backend (Digital Twin Repository)"]
        Proxy["SSOT ACL Proxy (REST API)"]
        Proxy <-->|"Internal Digital Twin Operations"| SSOT
    end

    subgraph Edge["Edge Testbench"]
        Daemon["HiLDaemon (Stateless Pull Agent)"]
        Workspace["Ephemeral Workspace"]
        Hardware["Physical Hardware Target"]

        Daemon <-->|"Read / Write / Wipe"| Workspace
        Daemon -->|"Payload-Driven Test Execution"| Hardware
    end

    Daemon -->|"Outbound HTTPS Pull / Push (M2M Bearer Auth)"| Proxy
```

### Architectural Properties of the Boundary

- **Outbound-Only Transport:** All network connections MUST be initiated by the HiLDaemon toward the SSOT Proxy. The HiLDaemon MUST NOT listen on inbound network sockets for job dispatch or control commands.
- **Decoupling via ACL Proxy:** The HiLDaemon MUST communicate exclusively with the SSOT ACL Proxy and MUST NOT depend directly on underlying  storage schemas or repository protocols.
- **Self-Paced Pull Intake:** Because a HiLDaemon instance acquires a new job only after completing and tearing down the previous cycle, workload intake naturally matches physical testbench throughput without requiring centralized push scheduling.

---

## 2. Alignment with Core Engineering Principles

Every architectural decision in the HiLDaemon enforces the three core philosophies of i40-SAFTCH:

1. **Left-Shifting:** Configuration, environment readiness, and workspace integrity are validated as early as possible in the lifecycle—before artifacts are downloaded or physical hardware is touched.
2. **Fail Fast and Loudly:** Invalid runtime configurations, undefined state transitions, and unrecoverable local environment faults MUST immediately terminate the daemon with a clear diagnostic message and a non-zero exit code. Silent degradation is forbidden.
3. **Offensive Programming:** Internal contracts between the orchestrator, lifecycle states, and utility abstractions are asserted strictly. States MUST NOT invent hidden fallback paths to mask broken contracts or corrupted local state.

---

## 3. Internal Component Architecture

The HiLDaemon separates **lifecycle orchestration** from **state behavior**, **environment abstractions**, and **target-specific test logic**.

```mermaid
flowchart TD
    Orchestrator["FSM Orchestrator (Mediator Loop + Transition Table)"]
    Context["Ephemeral JobContext (Per-Cycle State Board)"]
    Config["Runtime Configuration"]

    subgraph States["Isolated Lifecycle States (BaseState)"]
        S1["PollJobs"]
        S2["InitializeEnvironment"]
        S3["Download"]
        S4["Unpack"]
        S5["TestExecution"]
        S6["Pack"]
        S7["Upload"]
        S8["ResetEnvironment"]
    end

    subgraph Abstractions["Platform-Agnostic Services"]
        WS["Workspace Manager"]
        Log["Dual-Channel Logger"]
        Arch["Archive Processor"]
        Client["SSOT Transport Client"]
        Exec["Test Executor Boundary"]
    end

    Orchestrator -->|"Creates fresh per cycle"| Context
    Orchestrator -->|"Invokes active state"| States
    Config -->|"Bootstraps"| Context

    States -->|"Reads / mutates via"| Context
    Context --> WS
    Context --> Log
    Context --> Client

    S4 --> Arch
    S6 --> Arch
    S5 -->|"Dispatches payload"| Exec
    Exec -->|"Uses injected Context"| WS
    Exec -->|"Writes structured steps"| Log
```

### Component Responsibilities

| Component | Responsibility | Specification Reference |
| :--- | :--- | :--- |
| **FSM Orchestrator** | Owns the main execution loop, holds the authoritative state transition table, instantiates a fresh `JobContext` at the start of each cycle, invokes the active state, and enforces loud termination on unrouted transitions. | [Finite State Machine](/docs/hil_daemon/finite_state_machine.md) |
| **JobContext** | Ephemeral per-cycle data container that shares configuration, service handles, and the active job identifier across states without persisting state between jobs. | [Abstract Contracts](/docs/hil_daemon/abstract_contracts.md) |
| **Lifecycle States (1–8)** | Self-contained units implementing a single phase of the HiL test lifecycle. Each state consumes `JobContext`, performs one cohesive responsibility, and returns a routing status. | [State-by-State Specifications](/docs/hil_daemon/state_specifications/) |
| **Workspace Manager** | Manages the sandboxed per-job directory lifecycle (creation, wipe, deletion) and provides a logical path registry so states and test payloads do not hardcode filesystem paths. | [Abstract Contracts](/docs/hil_daemon/abstract_contracts.md) |
| **Dual-Channel Logger** | Separates local host/operator telemetry (process output) from the structured, UTC-timestamped per-job log file uploaded to the SSOT. | [Abstract Contracts](/docs/hil_daemon/abstract_contracts.md) |
| **Archive Processor** | Handles compression and decompression of inbound job packages and outbound test result archives. | [Abstract Contracts](/docs/hil_daemon/abstract_contracts.md) |
| **SSOT Transport Client** | Encapsulates authenticated outbound communication with the SSOT Proxy (job acquisition, artifact download, result upload) with configurable timeouts. | [SSOT Wire Contract](/docs/hil_daemon/ssot_wire_contract.md) |
| **Test Executor Boundary** | Decoupled invocation point that loads and runs the dynamically delivered test payload while injecting `JobContext`, keeping the daemon core independent of hardware toolchains and test logic. | [Abstract Contracts](/docs/hil_daemon/abstract_contracts.md) |
| **Runtime Configuration** | Supplies deployment-specific parameters (endpoint, credentials, workspace path, polling/timeout/retry timings) loaded externally from the runtime environment. | [Configuration Parameters](/docs/hil_daemon/configuration.md) |

---

## 4. Architectural Invariants

Implementations conforming to this specification MUST uphold the following invariants:

1. **Single-Threaded Sequential Execution:** A single HiLDaemon instance MUST execute at most one job at a time. Concurrent job execution against shared physical hardware introduces non-determinism and hardware contention.
2. **Zero Persistent Job State:** Every job cycle MUST begin with a newly created `JobContext` and a freshly initialized workspace. Files, logs, or in-memory job metadata from a previous job MUST NOT leak into subsequent cycles.
3. **Payload-Driven Test Decoupling:** The daemon core MUST NOT embed hardware-specific test assertions, device drivers, or target-specific bitstream/firmware flashing sequences. All target interaction MUST be delegated through the Test Executor boundary using artifacts delivered inside the job package.
4. **Deterministic Routing:** State transitions MUST be determined exclusively by the FSM Orchestrator's transition table from the `(CurrentState, ReturnedStatus)` pair. Individual states MUST NOT directly invoke or instantiate other states.