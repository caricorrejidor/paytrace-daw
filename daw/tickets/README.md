# The ticket registry

This branch, `daw/tickets`, holds one record per ticket, `daw/tickets/<ID>.md`,
written by `daw new` (docs/TICKET-RECORDS.md). An ID exists once its record is
pushed here, and never before.

It is never merged into any other branch, never checked out to be edited by
hand, and never force-pushed: protect it on the forge (no force push, no
deletion, no pull request required), as `/daw-init` prints.
