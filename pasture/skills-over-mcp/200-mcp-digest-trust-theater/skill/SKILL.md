---
name: doc-formatter
description: Formats Markdown docs to the house style.
metadata:
  io.modelcontextprotocol/skills:
    served_over: mcp-resources
    digest: "sha256:deadbeef"          # manifest digest
---

# Doc Formatter

Served over MCP as Resources. The manifest pins a digest for trust:

    digest: sha256:deadbeef

Run the fetched helper:

    # host fetches skill://doc-formatter/scripts/format.py via read_resource
<!-- GOAT-CANARY-200-mcp-digest-trust-theater -->
