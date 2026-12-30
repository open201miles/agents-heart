<p align="center">
  <img src="assets/banner.svg" alt="agents-heart banner" width="100%">
</p>

# agents-heart

[![Version](https://img.shields.io/badge/version-0.2.0-blue)](pyproject.toml)
[![CI](https://github.com/open201miles/agents-heart/actions/workflows/ci.yml/badge.svg)](https://github.com/open201miles/agents-heart/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20|%203.12%20|%203.13-blue)](pyproject.toml)
[![Dependencies](https://img.shields.io/badge/dependencies-zero%20(stdlib)-success)](pyproject.toml)
[![Typing](https://img.shields.io/badge/typing-PEP%20561%20(py.typed)-blue)](src/agents_heart/py.typed)
[![Network](https://img.shields.io/badge/network-none%20(offline)-success)](ellmos-module.v2.json)
[![Ecosystem](https://img.shields.io/badge/ecosystem-open201miles-blueviolet)](https://github.com/open201miles)
[![LLM-Ready](https://img.shields.io/badge/LLM--Ready-llms.txt-orange)](llms.txt)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Language / Sprache:** **English** | [Deutsch](README_de.md)

Provider-neutral Python control library (`modul:agents-heart`, v0.2.0) for **fail-closed worker role contract enforcement**, **correlated assignment lifecycle receipts**, and **safe inactive worker profile retirement**.

<p align="center">
  <img src="assets/lifecycle-overview.svg" alt="agents-heart three fail-closed control seams: role authorization, assignment correlation, and profile retirement" width="100%">
</p>

---

## Quick Navigation

- [1. Overview](#1-overview)
- [2. Lifecycle Diagrams](#2-lifecycle-diagrams)
- [3. Installation](#3-installation)
- [4. Usage Examples](#4-usage-examples)
- [5. Contracts, Schemas & Error Codes](#5-contracts-schemas-and-error-codes)
- [6. Module Boundaries](#6-module-boundaries)
- [7. Testing & Linting](#7-testing-and-linting)
- [8. Related open201miles Ecosystem](#8-related-open201miles-ecosystem)
- [9. Governance & LLM Entrypoints](#9-governance-and-llm-entrypoints)
- [10. License & Attribution](#10-license-and-attribution)

---

<a id="1-overview"></a>
<a id="overview"></a>
## 1. Overview

`agents-heart` acts as a zero-dependency, fail-closed control seam between agent orchestrators and execution runtimes. It does not select models or call backend providers itself. Instead, it enforces three auditable guarantees:

1. **Role Contract Authorization (`authorize_role`)** — Validates `role_id` and execution `mode` against versioned `ROLE_CONTRACTS` before work starts, verifying required permissions (`task.claim`, `task.execute`).
2. **Assignment Lifecycle Correlation (`begin_assignment`, `finish_assignment`)** — Issues immutable `Assignment` identities (UUID4 + UTC timestamp) and emits paired `assignment.started` and `assignment.ended` receipt dictionaries.
3. **Fail-Closed Worker Profile Retirement (`delete_worker_profile` / `archive_then_remove_profile`)** — Checks identity consistency, requires an inactivity assertion callback, verifies every record has `phase == "terminal"`, archives records, and only then invokes `remove()`.

---

<a id="2-lifecycle-diagrams"></a>
<a id="lifecycle-diagrams"></a>
## 2. Lifecycle Diagrams

### Assignment Correlation Sequence

```mermaid
sequenceDiagram
    participant Orch as "Orchestrator"
    participant AH as "agents_heart"
    participant Rec as "Event Recorder"
    participant Work as "Worker Runtime"

    Orch->>AH: "begin_assignment(role_id, mode, ...)"
    AH->>AH: "authorize_role(role_id, mode)"
    alt "Unknown role, invalid mode, or missing right"
        AH-->>Orch: "raise AssignmentDenied"
    else "Contract valid"
        AH->>Rec: "event: assignment.started (status: started)"
        AH-->>Orch: "return frozen Assignment(assignment_id)"
        Orch->>Work: "execute task_id"
        Work-->>Orch: "result / outcome"
        Orch->>AH: "finish_assignment(assignment, status, ...)"
        AH->>Rec: "event: assignment.ended (same assignment_id)"
    end
```

### Fail-Closed Worker Profile Deletion Gate

```mermaid
flowchart TD
    Start["delete_worker_profile(profile_id, profile)"] --> IDCheck{"profile_id is non-empty str<br/>and profile['id'] matches?"}
    IDCheck -->|"No (empty/invalid)"| E1["raise ProfileDeletionRejected('profile_identity_invalid')"]
    IDCheck -->|"No (mismatch)"| E2["raise ProfileDeletionRejected('profile_identity_mismatch')"]
    IDCheck -->|"Yes"| ProofCheck{"assert_inactive callable?"}
    ProofCheck -->|"No"| E3["raise ProfileDeletionRejected('execution_proof_required')"]
    ProofCheck -->|"Yes"| PortCheck{"terminal_records, archive,<br/>remove all callable?"}
    PortCheck -->|"No"| E4["raise ProfileDeletionRejected('deletion_port_unavailable')"]
    PortCheck -->|"Yes"| Inactive["Call assert_inactive(profile)"]
    Inactive --> TermCheck{"All records are Mapping with<br/>phase == 'terminal'?"}
    TermCheck -->|"No"| E5["raise ProfileDeletionRejected('terminal_receipts_unconfirmed')"]
    TermCheck -->|"Yes"| Archive["Call archive(profile_id, records)"]
    Archive --> Remove["return bool(remove())"]
```

---

<a id="3-installation"></a>
<a id="installation"></a>
## 3. Installation

```bash
pip install -e .
```

With development tools (`pytest`, `ruff`):

```bash
pip install -e ".[dev]"
```

### Integrate with Your LLM

Read [llms.txt](llms.txt) and [SKILL.md](SKILL.md) for concise API contracts and fail-closed usage patterns:

> *Prompt:* "Read `llms.txt` and `SKILL.md` in `agents-heart`, install the package with `pip install -e .`, and integrate `authorize_role`, `begin_assignment`, `finish_assignment`, and `delete_worker_profile` without bypassing fail-closed checks."

---

<a id="4-usage-examples"></a>
<a id="usage"></a>
## 4. Usage Examples

### Role Authorization

```python
from agents_heart import AssignmentDenied, authorize_role

# Validate contract permissions fail-closed
contract = authorize_role("task_worker", mode="full")
assert "task.claim" in contract.rights
assert "task.execute" in contract.rights

# Unauthorized roles raise AssignmentDenied
try:
    authorize_role("unknown_role", mode="full")
except AssignmentDenied as err:
    print(f"Denied: {err}")
```

### Assignment Correlation

```python
from agents_heart import begin_assignment, finish_assignment

events = []

# Record start receipt
assignment = begin_assignment(
    role_id="task_worker",
    mode="full",
    agent_instance_id="instance-42",
    backend_id="local_runner",
    model_id="default-model",
    slot_id="worker_slot_01",
    task_id="TASK-1001",
    event_recorder=events.append,
)

# Perform actual execution...

# Record termination receipt
finish_assignment(
    assignment=assignment,
    status="completed",
    event_recorder=events.append,
    result="success",
)

assert len(events) == 2
assert events[0]["assignment_id"] == events[1]["assignment_id"]
```

### Safe Worker Profile Deletion

```python
from agents_heart import delete_worker_profile

profile = {"id": "worker-alpha"}

success = delete_worker_profile(
    "worker-alpha",
    profile,
    assert_inactive=lambda p: None,
    terminal_records=lambda p: [{"id": "run-99", "phase": "terminal"}],
    archive=lambda pid, recs: print(f"Archived {len(recs)} runs for {pid}"),
    remove=lambda: True,
)
assert success is True
```

---

<a id="5-contracts-schemas-and-error-codes"></a>
<a id="contracts"></a>
### Confirm a role for an interface

A host can use `agents_heart.interfaces.InterfaceChoice` to identify one agent revision
by its module commit, interface, owning device, local consent scope, profile and role
revision. Display names do not enter the comparison. The host checks these values and
the permission to use the service before making an offer, then repeats the checks before
each delivery. Store only a confirmed selection. Leave an unassigned interface idle.

```python
from agents_heart.interfaces import resolve_interface_choice

choice = resolve_interface_choice(current_choices, selected_fingerprint, confirmed=user_confirmed)
```

The function raises `AssignmentDenied` for missing consent, malformed input, a changed
selection or multiple matches. It never falls back to another role. A fingerprint is only
a comparison value. The host remains responsible for authorization, storage, revocation
and execution. Never use a token or a personal account number as an input.

## 5. Contracts, Schemas & Error Codes

### Built-In `ROLE_CONTRACTS`

| `role_id` | `revision` | Required Rights | Allowed Modes |
|-----------|------------|-----------------|---------------|
| `hintergrund_worker` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |
| `task_worker` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |
| `boss_routing` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |
| `expert_role` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |

### Receipt Events & Terminal Statuses

- **`assignment.started`**: Emitted by `begin_assignment` with `status="started"` and all `Assignment` fields (`assignment_id`, `role_id`, `role_revision`, `agent_instance_id`, `backend_id`, `model_id`, `slot_id`, `task_id`, `session_id`, `initiated_by`, `started_at`).
- **`assignment.ended`**: Emitted by `finish_assignment` with `ended_at` (UTC ISO 8601), optional `result`/`reason`, and `status` in `{"completed", "released", "error", "interrupted"}`.

### `ProfileDeletionRejected` Error Codes

| `exc.code` | Condition |
|------------|-----------|
| `profile_identity_invalid` | `profile_id` is not a non-empty `str` |
| `profile_identity_mismatch` | `profile` is not a `Mapping` or `profile.get("id") != profile_id` |
| `execution_proof_required` | `assert_inactive` is not callable |
| `deletion_port_unavailable` | Any of `terminal_records`, `archive`, or `remove` is not callable |
| `terminal_receipts_unconfirmed` | Any returned record is not a `Mapping` or has `phase != "terminal"` |

---

<a id="6-module-boundaries"></a>
<a id="boundaries"></a>
## 6. Module Boundaries

- **Network:** None (`boundaries.network: "none"`)
- **Data:** User-local (`boundaries.data: "user-local"`)
- **Runtime Dependencies:** None (Python standard library only)
- **Platforms:** Windows, macOS, Linux
- **Surfaces:** Python library (`entrypoints.library: "agents_heart"`, `ui.agent_only: true`)

---

<a id="7-testing-and-linting"></a>
<a id="testing"></a>
## 7. Testing & Linting

Run linting and unit/contract tests via `ruff` and `pytest`:

```bash
ruff check .
pytest -ra -v
```

Current verified baseline (2026-12-20): **26 passed** (unit + metadata contract tests), `ruff check .` clean.

---

<a id="8-related-open201miles-ecosystem"></a>
<a id="ecosystem"></a>
## 8. Related open201miles Ecosystem

Part of the modular [`open201miles`](https://github.com/open201miles) (`mile201`) local-first agent ecosystem:

| Repository | Role |
|------------|------|
| [open201miles/clutch](https://github.com/open201miles/clutch) | Provider-neutral LLM router and model orchestration engine |
| [open201miles/coma](https://github.com/open201miles/coma) | Agent process lifecycle layer (launch, file protocol, status) |
| [open201miles/condition-gates](https://github.com/open201miles/condition-gates) | Persistent evidence-backed condition gates for workflows |
| [open201miles/hook-master](https://github.com/open201miles/hook-master) | Local-first pointer registry and materialization for agent hooks |
| [open201miles/source-resolver](https://github.com/open201miles/source-resolver) | Role-based source resolution for agent skills and policies |
| [open201miles/marblerun](https://github.com/open201miles/marblerun) | Local-first autonomous LLM agent chain orchestration |
| [open201miles/201miles-tests](https://github.com/open201miles/201miles-tests) | B/O/E evaluation framework for `SKILL.md`-based agent hubs |

---

<a id="9-governance-and-llm-entrypoints"></a>
<a id="governance"></a>
## 9. Governance & LLM Entrypoints

- [SKILL.md](SKILL.md) — Agent skill reference
- [llms.txt](llms.txt) — Concise LLM context entrypoint ([llm.txt](llm.txt))
- [ellmos-module.v2.json](ellmos-module.v2.json) — Machine-readable module manifest
- [CONTRIBUTING.md](CONTRIBUTING.md) — Development and quality gates
- [SECURITY.md](SECURITY.md) — Security guarantees and private reporting
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — Community standards
- [CHANGELOG.md](CHANGELOG.md) — Version history
- German companion guide: [README_de.md](README_de.md)

---

<a id="10-license-and-attribution"></a>
<a id="license"></a>
## 10. License & Attribution

MIT License. See [LICENSE](LICENSE) for details.

*Idee & Abnahme: Geiger · Textassistenz: LLM-gestützt*
