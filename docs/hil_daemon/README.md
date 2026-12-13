# Hardware-in-the-Loop Daemon (HiLDaemon)

> [!NOTE]
>
> This documentation defines the **language- and hardware-agnostic specification** of the i40-SAFTCH HiLDaemon. It serves as the authoritative architectural baseline that concrete target implementations (in any programming language and/or on any edge hardware) must conform to.

> [!INFO]
>
> The documentation follows BCP 14 ([RFC 8174](https://www.rfc-editor.org/rfc/rfc8174))

---

## Overview

The **HiLDaemon** is the edge-side execution agent of the **i40-SAFTCH** distributed Hardware-in-the-Loop (HiL) testing framework. Deployed directly on (or coupled to) a physical hardware target, its sole responsibility is to continuously acquire pending test jobs from the Single Source of Truth (SSOT) Proxy, execute them inside a clean, isolated environment, and return the resulting logs and test artifacts.

Rather than exposing inbound control ports on lab or shop-floor devices, the HiLDaemon operates on a **stateless, pull execution model**:

- **Outbound-Only Communication:** The edge node initiates all requests to the SSOT Proxy, bypassing inbound firewall rules, NAT boundaries, and complex VPN setups.
- **Self-Paced Execution:** A daemon only polls for a new job once the previous test cycle has completed and been torn down, naturally matching workload intake to actual hardware capacity.
- **Zero Persistent Job State:** Every test cycle starts from a fresh execution context and a clean workspace, ensuring deterministic, repeatable hardware validation without cross-job side effects.
- **Strict Failure Transparency:** Guided by i40-SAFTCH's core philosophies, the daemon reports job-level failures back to the SSOT while halting immediately and loudly on unrecoverable local environment faults.

---

## Detailed Documentation

This `README.md` serves as the entry point for the HiLDaemon specification. Detailed architectural, behavioral, and protocol definitions are organized into the following modular documents:

| Document | Description |
| :--- | :--- |
| [**Architecture**](/docs/hil_daemon/architecture.md) | High-level component architecture of the HiLDaemon |
| [**Finite State Machine**](/docs/hil_daemon/finite_state_machine.md) | FSM diagram |
| [**State-by-State Specifications**](/docs/hil_daemon/state_specifications/) | Directory containing detailed behavioral contracts for every lifecycle state |
| [**Abstract Contracts**](/docs/hil_daemon/abstract_contracts.md) | Hardware-target - and platform-agnostic interface contracts |
| [**Configuration Parameters**](/docs/hil_daemon/configuration.md) | Required runtime configuration keys |
| [**SSOT Wire Contract**](/docs/hil_daemon/ssot_wire_contract.md) | Transport-level API definition |