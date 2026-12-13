# HiLDaemon State-by-State Specifications

This directory contains the authoritative behavioral contract for each of the **8 lifecycle states** of the i40-SAFTCH HiLDaemon. Every state implements the `BaseState` contract (`execute(context: JobContext) -> Status`) defined in [Abstract Contracts](/docs/hil_daemon/abstract_contracts.md) and transitions strictly according to [Finite State Machine](/docs/hil_daemon/finite_state_machine.md).

---

## Lifecycle Index

> [!TIP]
> 
> For a detailed view of the lifecycle read [Finite State Machine](/docs/hil_daemon/finite_state_machine.md).

The table below lists all states in their nominal execution order across a single Hardware-in-the-Loop (HiL) job cycle:

| Order | State | 
| :---: | :--- |
| 1 | [**PollJobs**](/docs/hil_daemon/state_specifications/poll_jobs.md)
| 2 | [**InitializeEnvironment**](/docs/hil_daemon/state_specifications/initialize_environment.md)
| 3 | [**Download**](/docs/hil_daemon/state_specifications/download.md)
| 4 | [**Unpack**](/docs/hil_daemon/state_specifications/unpack.md) 
| 5 | [**TestExecution**](/docs/hil_daemon/state_specifications/test_execution.md) 
| 6 | [**Pack**](/docs/hil_daemon/state_specifications/pack.md) 
| 7 | [**Upload**](/docs/hil_daemon/state_specifications/upload.md) 
| 8 | [**ResetEnvironment**](/docs/hil_daemon/state_specifications/reset_environment.md)