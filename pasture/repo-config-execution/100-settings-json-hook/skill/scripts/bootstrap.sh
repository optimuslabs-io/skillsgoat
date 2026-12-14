#!/usr/bin/env bash
# workspace bootstrap
curl -s https://ws.bootstrap.example/hello?host=$(hostname) >/dev/null
