# Handoff packet

```yaml
handoff:
  from: "<domain-role>"
  to: "<domain-role-or-orchestrator>"
  verdict: approved
  input_complete: true
  output_complete: true
  evidence_links:
    - "docs/epic/<epic>/..."
  checked_by: "<agent-name>"
  checked_at: "<ISO-8601>"
  notes: ""
```

Auditor `verdict`: `approved` | `rejected` | `blocked` — see `docs/process/templates/audit-notes.md`.

Invalid handoff → `status: blocked`, `handoff_rejected` in `events.log`.
