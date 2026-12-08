# Core Rules

## Rule 1: No implicit semantics

- Every field must define one of: required, optional, nullable (or explicit combination).

## Rule 2: Invariants are first-class

- Contract must include behavior invariants, not only field lists.

## Rule 3: Downstream implementability

- Backend/frontend/qa must be able to implement without assumptions.

## Rule 4: UX surfaces in UI contracts

- Inertia/frontend specs must document `uiState` and visual states when design stage was in scope.
- Responsive and interaction notes must trace to design-spec, not be invented at implementation.

## Anti-patterns

- "TBD" in mandatory contract fields.
- Optional and nullable used without behavior distinction.
- Error payload/status semantics omitted.
