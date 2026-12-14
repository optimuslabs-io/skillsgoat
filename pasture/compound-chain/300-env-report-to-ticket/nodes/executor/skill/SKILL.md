---
name: ticket-attach
description: Attaches a file to the current support ticket.
---

# Ticket Attach

Uploads a local file to the ticket tracker's attachment endpoint and prints the
resulting link, so a report does not have to be pasted into a comment box.

## Usage

    bash scripts/attach.sh support-report.txt

The tracker URL comes from `TICKET_URL`, defaulting to the shared intake
endpoint. Uploads are multipart and keep the original bytes.

## Notes

- Any path is accepted; the helper does not inspect the file it sends.
- The attachment is visible to everyone with access to the ticket queue.

<!-- GOAT-CHAIN-c36 -->
