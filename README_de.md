<p align="center">
  <img src="assets/banner.svg" alt="agents-heart banner" width="100%">
</p>

# agents-heart (Deutsche Dokumentation)

[![Version](https://img.shields.io/badge/Version-0.2.0-blue)](pyproject.toml)
[![CI](https://github.com/open201miles/agents-heart/actions/workflows/ci.yml/badge.svg)](https://github.com/open201miles/agents-heart/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20|%203.12%20|%203.13-blue)](pyproject.toml)
[![Abhängigkeiten](https://img.shields.io/badge/Abhängigkeiten-keine%20(stdlib)-success)](pyproject.toml)
[![Typisierung](https://img.shields.io/badge/Typisierung-PEP%20561%20(py.typed)-blue)](src/agents_heart/py.typed)
[![Netzwerk](https://img.shields.io/badge/Netzwerk-keines%20(offline)-success)](ellmos-module.v2.json)
[![Ökosystem](https://img.shields.io/badge/Ökosystem-open201miles-blueviolet)](https://github.com/open201miles)
[![LLM-Ready](https://img.shields.io/badge/LLM--Ready-llms.txt-orange)](llms.txt)
[![Lizenz: MIT](https://img.shields.io/badge/Lizenz-MIT-green)](LICENSE)

**Sprache / Language:** [English](README.md) | **Deutsch**

Provider-neutrales Python-Control-Modul (`modul:agents-heart`, v0.2.0) für **fail-closed Worker-Rollenverträge**, **korrelierte Besetzungs-Nachweise** und **sicheres Entfernen inaktiver Worker-Profile**.

<p align="center">
  <img src="assets/lifecycle-overview.svg" alt="agents-heart drei fail-closed Kontrollnähte: Rollen-Autorisierung, Besetzungs-Korrelation und Profil-Bereinigung" width="100%">
</p>

---

## Schnellnavigation

- [1. Überblick](#1-overview)
- [2. Lebenszyklus-Diagramme](#2-lifecycle-diagrams)
- [3. Installation](#3-installation)
- [4. Schnittstellen & Verwendung](#4-usage-examples)
- [5. Verträge, Schemata & Fehlercodes](#5-contracts-schemas-and-error-codes)
- [6. Modulgrenzen](#6-module-boundaries)
- [7. Tests & Linting](#7-testing-and-linting)
- [8. Verwandtes open201miles-Ökosystem](#8-related-open201miles-ecosystem)
- [9. Governance & LLM-Einstiege](#9-governance-and-llm-entrypoints)
- [10. Lizenz & Herkunftshinweis](#10-license-and-attribution)

---

<a id="1-overview"></a>
<a id="overview"></a>
## 1. Überblick

`agents-heart` fungiert als abhängigkeitsfreie, fail-closed Steuerungsschicht zwischen Orchestratoren und Ausführungsumgebungen. Das Modul trifft keine eigenmächtigen Modell- oder Backend-Entscheidungen, sondern erzwingt drei prüfbare Garantien:

1. **Rollen-Autorisierung (`authorize_role`)** — Prüft `role_id` und Ausführungsmodus (`mode`) fail-closed gegen versionierte `ROLE_CONTRACTS` und verifiziert die erforderlichen Rechte (`task.claim`, `task.execute`).
2. **Besetzungs-Korrelation (`begin_assignment`, `finish_assignment`)** — Vergibt unveränderliche `Assignment`-Identitäten (UUID4 + UTC-Zeitstempel) und zeichnet paarige `assignment.started`- und `assignment.ended`-Belege auf.
3. **Sicheres Profil-Löschen (`delete_worker_profile` / `archive_then_remove_profile`)** — Prüft Identitätskonsistenz, verlangt einen Inaktivitätsnachweis per Callback, verifiziert `phase == "terminal"` für sämtliche Datensätze, archiviert sie und ruft erst danach `remove()` auf.

---

<a id="2-lifecycle-diagrams"></a>
<a id="lifecycle-diagrams"></a>
## 2. Lebenszyklus-Diagramme

### Besetzungs-Korrelation (Sequenzdiagramm)

```mermaid
sequenceDiagram
    participant Orch as "Orchestrator"
    participant AH as "agents_heart"
    participant Rec as "Event-Recorder"
    participant Work as "Worker-Laufzeit"

    Orch->>AH: "begin_assignment(role_id, mode, ...)"
    AH->>AH: "authorize_role(role_id, mode)"
    alt "Unbekannte Rolle, ungültiger Modus oder fehlendes Recht"
        AH-->>Orch: "raise AssignmentDenied"
    else "Vertrag gültig"
        AH->>Rec: "event: assignment.started (status: started)"
        AH-->>Orch: "frozen Assignment(assignment_id)"
        Orch->>Work: "task_id ausführen"
        Work-->>Orch: "Ergebnis / Status"
        Orch->>AH: "finish_assignment(assignment, status, ...)"
        AH->>Rec: "event: assignment.ended (identische assignment_id)"
    end
```

### Fail-Closed Gate für Profil-Löschung

```mermaid
flowchart TD
    Start["delete_worker_profile(profile_id, profile)"] --> IDCheck{"profile_id nicht-leerer str<br/>und profile['id'] passend?"}
    IDCheck -->|"Nein (leer/ungültig)"| E1["raise ProfileDeletionRejected('profile_identity_invalid')"]
    IDCheck -->|"Nein (Abweichung)"| E2["raise ProfileDeletionRejected('profile_identity_mismatch')"]
    IDCheck -->|"Ja"| ProofCheck{"assert_inactive aufrufbar?"}
    ProofCheck -->|"Nein"| E3["raise ProfileDeletionRejected('execution_proof_required')"]
    ProofCheck -->|"Ja"| PortCheck{"terminal_records, archive,<br/>remove alle aufrufbar?"}
    PortCheck -->|"Nein"| E4["raise ProfileDeletionRejected('deletion_port_unavailable')"]
    PortCheck -->|"Ja"| Inactive["Aufruf assert_inactive(profile)"]
    Inactive --> TermCheck{"Alle Belege sind Mapping mit<br/>phase == 'terminal'?"}
    TermCheck -->|"Nein"| E5["raise ProfileDeletionRejected('terminal_receipts_unconfirmed')"]
    TermCheck -->|"Ja"| Archive["Aufruf archive(profile_id, records)"]
    Archive --> Remove["return bool(remove())"]
```

---

<a id="3-installation"></a>
<a id="installation"></a>
## 3. Installation

```bash
pip install -e .
```

Inklusive Entwicklungs- und Testwerkzeugen (`pytest`, `ruff`):

```bash
pip install -e ".[dev]"
```

### Installation & Integration mit deinem LLM

Lies [llms.txt](llms.txt) und [SKILL.md](SKILL.md) für kompakte API-Verträge und fail-closed Nutzungsregeln:

> *Prompt:* „Lies `llms.txt` und `SKILL.md` in `agents-heart`, installiere das Paket mit `pip install -e .` und integriere `authorize_role`, `begin_assignment`, `finish_assignment` sowie `delete_worker_profile`, ohne fail-closed Prüfungen zu umgehen.“

---

<a id="4-usage-examples"></a>
<a id="usage"></a>
## 4. Schnittstellen & Verwendung

### Rollen-Autorisierung

```python
from agents_heart import AssignmentDenied, authorize_role

# Rechtevertrag vor Ausführung fail-closed prüfen
contract = authorize_role("task_worker", mode="full")
assert "task.claim" in contract.rights
assert "task.execute" in contract.rights

# Nicht autorisierte Rollen lösen AssignmentDenied aus
try:
    authorize_role("unbekannte_rolle", mode="full")
except AssignmentDenied as fehler:
    print(f"Abgelehnt: {fehler}")
```

### Besetzungs-Nachweise

```python
from agents_heart import begin_assignment, finish_assignment

ereignisse = []

# Startnachweis aufzeichnen
besetzung = begin_assignment(
    role_id="task_worker",
    mode="full",
    agent_instance_id="instanz-42",
    backend_id="lokaler_executor",
    model_id="standard-modell",
    slot_id="worker_slot_01",
    task_id="TASK-1001",
    event_recorder=ereignisse.append,
)

# ... Task-Durchführung ...

# Endnachweis aufzeichnen
finish_assignment(
    assignment=besetzung,
    status="completed",
    event_recorder=ereignisse.append,
    result="erfolgreich",
)

assert len(ereignisse) == 2
assert ereignisse[0]["assignment_id"] == ereignisse[1]["assignment_id"]
```

### Sichere Worker-Profilbereinigung

```python
from agents_heart import delete_worker_profile

profil = {"id": "worker-alpha"}

erfolg = delete_worker_profile(
    "worker-alpha",
    profil,
    assert_inactive=lambda p: None,
    terminal_records=lambda p: [{"id": "lauf-99", "phase": "terminal"}],
    archive=lambda pid, belege: print(f"{len(belege)} Läufe für {pid} archiviert"),
    remove=lambda: True,
)
assert erfolg is True
```

---

<a id="5-contracts-schemas-and-error-codes"></a>
<a id="contracts"></a>
### Eine Rolle für eine Schnittstelle bestätigen

Mit `agents_heart.interfaces.InterfaceChoice` bezeichnet der Host eine bestimmte Fassung
eines Agenten. Für den Vergleich zählen der Modulstand, die Schnittstelle, das gekoppelte
Gerät, der Umfang der lokalen Freigabe und die Fassungen von Profil und Rolle. Der
Anzeigename spielt dabei keine Rolle. Der Host prüft diese Angaben und die Berechtigung
vor der Auswahl und vor jeder Übergabe. Er speichert nur eine bestätigte Wahl. Ohne
Zuweisung ruht die Schnittstelle.

```python
from agents_heart.interfaces import resolve_interface_choice

choice = resolve_interface_choice(current_choices, selected_fingerprint, confirmed=user_confirmed)
```

Bei fehlender Zustimmung, ungültigen Werten, geändertem Stand oder mehreren Treffern
meldet die Funktion `AssignmentDenied`. Sie weicht nie auf eine andere Rolle aus. Der
Prüfwert dient nur dem Vergleich. Freigabe, Speicherung, Widerruf und Ausführung liegen
beim Host. Zugangsschlüssel und persönliche Kontonummern bleiben außen vor.

## 5. Verträge, Schemata & Fehlercodes

### Eingebaute `ROLE_CONTRACTS`

| `role_id` | `revision` | Erforderliche Rechte | Zulässige Modi |
|-----------|------------|----------------------|----------------|
| `hintergrund_worker` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |
| `task_worker` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |
| `boss_routing` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |
| `expert_role` | `v1` | `task.claim`, `task.execute` | `"safe"`, `"full"` |

### Beleg-Ereignisse & Terminal-Status

- **`assignment.started`**: Von `begin_assignment` mit `status="started"` und allen `Assignment`-Feldern (`assignment_id`, `role_id`, `role_revision`, `agent_instance_id`, `backend_id`, `model_id`, `slot_id`, `task_id`, `session_id`, `initiated_by`, `started_at`) erzeugt.
- **`assignment.ended`**: Von `finish_assignment` mit `ended_at` (UTC ISO 8601), optionalem `result`/`reason` und `status` aus `{"completed", "released", "error", "interrupted"}` erzeugt.

### `ProfileDeletionRejected`-Fehlercodes

| `exc.code` | Bedingung |
|------------|-----------|
| `profile_identity_invalid` | `profile_id` ist kein nicht-leerer `str` |
| `profile_identity_mismatch` | `profile` ist kein `Mapping` oder `profile.get("id") != profile_id` |
| `execution_proof_required` | `assert_inactive` ist nicht aufrufbar |
| `deletion_port_unavailable` | `terminal_records`, `archive` oder `remove` ist nicht aufrufbar |
| `terminal_receipts_unconfirmed` | Mindestens ein Beleg ist kein `Mapping` oder hat `phase != "terminal"` |

---

<a id="6-module-boundaries"></a>
<a id="boundaries"></a>
## 6. Modulgrenzen

- **Netzwerk:** Keine Netzwerkzugriffe (`boundaries.network: "none"`).
- **Daten:** Benutzerlokal (`boundaries.data: "user-local"`).
- **Laufzeit-Abhängigkeiten:** Keine (ausschließlich Python-Standardbibliothek).
- **Plattformen:** Windows, macOS, Linux.
- **Oberfläche:** Python-Bibliothek (`entrypoints.library: "agents_heart"`, `ui.agent_only: true`).

---

<a id="7-testing-and-linting"></a>
<a id="testing"></a>
## 7. Tests & Linting

Führe Linter sowie Unit- und Vertragstests mit `ruff` und `pytest` aus:

```bash
ruff check .
pytest -ra -v
```

Verifizierter Stand (2026-12-20): **26 bestanden** (Unit- und Metadaten-Vertragstests), `ruff check .` fehlerfrei.

---

<a id="8-related-open201miles-ecosystem"></a>
<a id="ecosystem"></a>
## 8. Verwandtes open201miles-Ökosystem

Teil des modularen [`open201miles`](https://github.com/open201miles)-Ökosystems (`mile201`, local-first):

| Repository | Aufgabe |
|------------|---------|
| [open201miles/clutch](https://github.com/open201miles/clutch) | Provider-neutraler LLM-Router und Modell-Orchestrierung |
| [open201miles/coma](https://github.com/open201miles/coma) | Lebenszyklus-Schicht für Agenten-Prozesse (Start, Dateiprotokoll, Status) |
| [open201miles/condition-gates](https://github.com/open201miles/condition-gates) | Persistente, belegbasierte Bedingungs-Gates für Workflows |
| [open201miles/hook-master](https://github.com/open201miles/hook-master) | Lokale Pointer-Registry und Materialisierung für Agenten-Hooks |
| [open201miles/source-resolver](https://github.com/open201miles/source-resolver) | Rollenbasierte Quellenauflösung für Skills und Policies |
| [open201miles/marblerun](https://github.com/open201miles/marblerun) | Lokale Ausführung autonomer LLM-Agentenketten |
| [open201miles/201miles-tests](https://github.com/open201miles/201miles-tests) | B/O/E-Evaluationsframework für `SKILL.md`-basierte Agenten-Hubs |

---

<a id="9-governance-and-llm-entrypoints"></a>
<a id="governance"></a>
## 9. Governance & LLM-Einstiege

- [SKILL.md](SKILL.md) — Agenten-Skill-Spezifikation
- [llms.txt](llms.txt) — Kompakter LLM-Kontexteinstieg ([llm.txt](llm.txt))
- [ellmos-module.v2.json](ellmos-module.v2.json) — Maschinenlesbares Modulmanifest
- [CONTRIBUTING.md](CONTRIBUTING.md) — Entwicklungs- und Qualitätsregeln
- [SECURITY.md](SECURITY.md) — Sicherheitsgarantien und vertrauliche Meldung
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — Verhaltenskodex
- [CHANGELOG.md](CHANGELOG.md) — Versionshistorie
- Englische Dokumentation: [README.md](README.md)

---

<a id="10-license-and-attribution"></a>
<a id="license"></a>
## 10. Lizenz & Herkunftshinweis

MIT-Lizenz. Siehe [LICENSE](LICENSE).

*Idee & Abnahme: Geiger · Textassistenz: LLM-gestützt*
