# Security Policy / Sicherheitsrichtlinie

> **Response times:** This is a small open-source project. All response times named in this repository are goals, not commitments.
>
> **Antwortzeiten:** Dies ist ein kleines Open-Source-Projekt. Alle in diesem Repository genannten Antwortzeiten sind Ziele, keine Zusagen.

[English](#english) | [Deutsch](#deutsch)

---

## English

### Supported Versions
Security fixes target the latest `0.2.x` release line on `main`.

### Security Model & Boundaries
- **Network:** `none` — `agents-heart` performs zero network I/O and no external telemetry.
- **Data:** `user-local` — all assignment receipts and role validations run purely in-memory via caller-supplied callbacks.
- **Fail-Closed Guarantees:**
  - `authorize_role` rejects unknown roles, unknown modes (`safe`/`full` only), and incomplete permission sets via `AssignmentDenied`.
  - `delete_worker_profile` rejects invalid/mismatched identities, missing execution proofs, unavailable callbacks, or non-terminal archived records (`phase != "terminal"`) via `ProfileDeletionRejected` before archiving or deleting.

### Reporting a Vulnerability
Please **do not** disclose security vulnerabilities in public issues.
Report issues privately via:
- [GitHub Private Vulnerability Reporting (Security Advisories)](https://github.com/open201miles/agents-heart/security/advisories/new) on `open201miles/agents-heart`
- **Fallback if the link above shows no reporting form** (private reporting is not enabled for this repository): open a [detail-free security contact request](https://github.com/open201miles/agents-heart/issues/new?template=security-contact.md&title=Security%20contact%20request) that contains only the words "Security contact request" - no vulnerability details, logs, paths or data. A maintainer will then arrange a private channel.
- There is currently no monitored security mailbox; please do not report by e-mail and never put vulnerability details into a public issue.

Target initial response time: within **48 hours** (best-effort target, not a contractual guarantee).

---

## Deutsch

### Unterstützte Versionen
Sicherheitskorrekturen richten sich an die aktuelle `0.2.x`-Linie auf `main`.

### Sicherheitsmodell & Grenzen
- **Netzwerk:** `none` — `agents-heart` führt keinerlei Netzwerk-I/O oder externe Telemetrie aus.
- **Daten:** `user-local` — sämtliche Besetzungsnachweise und Rollenprüfungen laufen rein im Speicher über übergebene Callbacks.
- **Fail-Closed-Garantien:**
  - `authorize_role` lehnt unbekannte Rollen, unbekannte Modi (nur `safe`/`full`) und unvollständige Rechteverträge mit `AssignmentDenied` ab.
  - `delete_worker_profile` lehnt ungültige/abweichende Identitäten, fehlende Ausführungsnachweise, fehlende Port-Callbacks oder nicht-terminale Datensätze (`phase != "terminal"`) mit `ProfileDeletionRejected` ab, bevor archiviert oder gelöscht wird.

### Sicherheitslücken melden
Bitte Sicherheitslücken **nicht** in öffentlichen Issues melden, sondern vertraulich über:
- [GitHub Private Vulnerability Reporting (Security Advisories)](https://github.com/open201miles/agents-heart/security/advisories/new) in `open201miles/agents-heart`
- **Ausweichweg, falls der Link oben kein Meldeformular zeigt** (private Meldungen sind für dieses Repository nicht aktiviert): eine [detailfreie Sicherheitskontakt-Anfrage](https://github.com/open201miles/agents-heart/issues/new?template=security-contact.md&title=Security%20contact%20request) eröffnen, die nur die Worte „Security contact request“ enthält - keine Schwachstellendetails, Logs, Pfade oder Daten. Ein Maintainer vereinbart dann einen vertraulichen Kanal.
- Derzeit gibt es kein überwachtes Postfach für Sicherheitsmeldungen; bitte nicht per E-Mail melden und niemals Schwachstellendetails in ein öffentliches Issue schreiben.

Angestrebte Erstreaktionszeit: innerhalb von **48 Stunden** (Best-Effort-Ziel, keine vertragliche Zusage).
