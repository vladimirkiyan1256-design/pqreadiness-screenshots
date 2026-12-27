# `.mlai/CONVENTIONS.md` restoration (item 4)

- File at `4e6d37fa22eb81d3c4e89edc7873ff616f3b5492`: 29 lines, 12107 bytes.
- Working-tree file after remediation: byte-identical to `4e6d37f` (`git diff 4e6d37f -- .mlai/CONVENTIONS.md` is empty).
- The file is not part of the S2 source diff.
- Existing deletions in the final diff: **none**.

## What the pre-remediation working-tree version contained

Compared with `4e6d37f`, the pre-remediation working tree deleted several existing technical rules and left two added bullets:

1. `- Three silent gates found on geth. (1) A selector is not a package: ...` (detection-engine convention, unrelated to S2)
2. `- Never report success while a current check fails; name the failing check in the final message.` (agent reporting rule, already covered by the process instructions)

## Decision

Both added bullets were dropped and the complete `4e6d37f` content restored. Neither is required by the S2 change; they are unrelated to reports/registry/JVM/seccomp and can be re-proposed separately as their own convention change. The final diff therefore contains no `.mlai/CONVENTIONS.md` deletion or addition.
