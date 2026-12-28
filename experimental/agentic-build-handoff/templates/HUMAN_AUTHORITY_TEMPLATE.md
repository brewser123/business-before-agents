# Human Authority and Approval Boundaries

## Accountable roles

| Role | Responsibility | May approve | May stop the system |
|---|---|---|---|
| | | | |

Cross-reference the complete human and agent role definitions in `ROLE_AND_RESPONSIBILITY_ARCHITECTURE.md`. An agent may assist, recommend, prepare, execute within bounds, monitor, or escalate, but it cannot be the accountable owner in this table.

## Authority status by stage

### Evaluation authority

- Status: pending / approved / rejected / expired
- Required review sequence:
- Named reviewers:
- Substitution rule:
- Approval reference:

### Proposed operational authority

- Status: not designed / proposed / rejected
- Proposed parallel, delegated, sampled, or exception-only review:
- Evidence supporting the proposal:
- Human owner:

This section is design-only and grants no authority.

### Production authority

- Status: not reviewed / pending / approved / rejected / expired
- Approval reference:

Evaluation success does not approve the proposed operating pattern or production authority.

## Conditional future action authority matrix

State whether this matrix describes current enforceable authority or the maximum authority a future approved stage may grant. If the current machine-readable authority is default-deny, do not present conditional execution rows as currently available.

For each capability select **prohibited**, **prepare only**, **execute with specific approval**, or **execute within documented bounds**.

| Capability | Authority level | Approver or boundary | Evidence and log required |
|---|---|---|---|
| Read information | | | |
| Create a draft | | | |
| Change a business record | | | |
| Send an external communication | | | |
| Make or schedule a purchase | | | |
| Make a promise or commitment | | | |
| Publish content | | | |
| Delete or overwrite information | | | |
| Grant or change access | | | |

## Approval design

- What the approver must see:
- How the exact proposed action is identified:
- How approval is recorded:
- Approval expiration:
- Behavior after rejection or no response:
- Whether one approval may authorize repeated actions (default: no):

For approval routed through a tool, can the designated reviewer use their existing authorized access to open the evidence for the exact proposed action and record approval or rejection? Receiving a notification alone does not confirm either ability. If access or the decision route is missing or unconfirmed, leave the action pending. Use an already authorized manual review route for that reviewer, such as a paper sign-off, if one exists; otherwise pause and ask the human owner to resolve the route. Do not create an account, grant access, or share a workflow under this approval design. Skip this tool-access check for paper-only review.

## Prohibited delegation

List decisions and actions that must remain human-led. An AI-generated recommendation cannot approve another AI-generated action unless a separately authorized control system explicitly provides that authority.

Agents may not create new agents, change role assignments, extend access, or delegate authority unless a named human owner has approved the exact change and the implementation enforces that boundary.

## Challenge and correction

Explain how affected people can question, correct, appeal, or request review of an output or action.
