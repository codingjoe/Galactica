#!/usr/bin/env python3
"""Render Copilot JSON Lines events as a readable Markdown audit trail."""

import json
import re
import sys


class AuditTrail:
    LIMIT_BYTES = 900 * 1024
    EXCERPT_CHARS = 2000

    def __init__(self, source):
        self.source = source

    def calculate_fence(self, value):
        longest = max((len(match.group()) for match in re.finditer(r"`+", value)), default=0)
        return "`" * max(3, longest + 1)

    def truncate(self, value, length_chars=EXCERPT_CHARS):
        if not isinstance(value, str):
            value = json.dumps(value, ensure_ascii=False, indent=2)
        if len(value) <= length_chars:
            return value
        return value[:length_chars] + "\n[truncated]"

    def format_document(self, sections, truncated):
        body = []
        used_bytes = 0
        for section in sections:
            section_bytes = len(section.encode("utf-8"))
            if used_bytes + section_bytes + 2 > self.LIMIT_BYTES:
                truncated = True
                break
            body.append(section)
            used_bytes += section_bytes + 2

        lines = ["\n<details>\n<summary>Audit trail</summary>\n\n"]
        lines.append("\n\n".join(body) if body else "_No transcript entries._")
        if truncated:
            lines.append("\n\n[transcript truncated]")
        lines.append("\n\n</details>\n")
        return "".join(lines)

    def render(self):
        with open(self.source, "rb") as handle:
            data = handle.read()
        truncated = len(data) > self.LIMIT_BYTES
        text = data[: self.LIMIT_BYTES].decode("utf-8", "ignore")

        sections = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            event_type = event.get("type")
            payload = event.get("data") or {}
            if not isinstance(payload, dict):
                continue
            if event_type == "assistant.message":
                reasoning = (payload.get("reasoningText") or "").strip()
                content = (payload.get("content") or "").strip()
                if reasoning:
                    sections.append("**Reasoning**\n\n" + reasoning)
                if content:
                    sections.append("**Message**\n\n" + content)
                for request in payload.get("toolRequests") or []:
                    name = request.get("name") or "tool"
                    arguments = request.get("arguments")
                    if isinstance(arguments, str):
                        try:
                            arguments = json.dumps(json.loads(arguments), ensure_ascii=False, indent=2)
                        except json.JSONDecodeError:
                            pass
                    arguments = self.truncate(arguments)
                    fence = self.calculate_fence(arguments)
                    sections.append(f"**Tool call:** `{name}`\n\n{fence}text\n{arguments}\n{fence}")
            elif event_type == "tool.execution_complete":
                result = payload.get("result") or {}
                content = result.get("content") if isinstance(result, dict) else None
                if not content:
                    continue
                label = "error" if payload.get("success") is False else "result"
                content = self.truncate(content)
                fence = self.calculate_fence(content)
                sections.append(f"**Tool {label}**\n\n{fence}text\n{content}\n{fence}")

        return self.format_document(sections, truncated)

    def write(self, target):
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(self.render())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"usage: {sys.argv[0]} SOURCE TARGET", file=sys.stderr)
        raise SystemExit(2)
    AuditTrail(sys.argv[1]).write(sys.argv[2])
