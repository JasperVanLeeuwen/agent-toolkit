"""Reads YAML frontmatter from SKILL.md and role files, without a YAML library.

Only the subset skills actually use is accepted:

- `key: value` maps, nested by indentation with spaces;
- plain, 'single-quoted' and "double-quoted" scalars (quoted ones on one line);
- literal `|` and folded `>` block scalars, with optional `-` or `+` chomping;
- block lists of scalars (`- item`) and one-line flow lists of scalars (`[a, "b"]`);
- full-line comments and ` # trailing` comments.

Plain `true`/`false` become booleans and `null`/`~`/empty become None; every other
scalar, numbers included, stays a string. Anything else is a FrontmatterError naming the
line: the parser never guesses.
"""

from __future__ import annotations

import re
import string
from dataclasses import dataclass
from typing import Any

_KEY = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]*\Z")
_KEY_COLON = re.compile(r":(?= |\Z)")
_BLOCK_HEADER = re.compile(r"([|>])([+-]?)(?:\s+#.*)?\Z")
_TRUE = {"true", "True", "TRUE"}
_FALSE = {"false", "False", "FALSE"}
_NULL = {"null", "Null", "NULL", "~"}
_ESCAPES = {'"': '"', "\\": "\\", "n": "\n", "t": "\t"}


class FrontmatterError(ValueError):
    def __init__(self, reason: str, line: int, file: str | None = None):
        self.reason = reason
        self.line = line
        self.file = file
        where = f"{file}:{line}" if file else f"line {line}"
        super().__init__(f"{where}: {reason}")


@dataclass(frozen=True)
class Frontmatter:
    data: dict[str, Any] | None  # None when the text has no frontmatter
    body: str  # the text after the closing line, line endings untouched
    body_offset: int  # where `body` starts in the original text


@dataclass(frozen=True)
class _Line:
    text: str  # without its line ending
    no: int  # 1-based line number in the original text


def parse_frontmatter(text: str, file: str | None = None) -> Frontmatter:
    """Splits `text` into frontmatter values and body. See the module docstring."""
    start = 1 if text.startswith("\ufeff") else 0
    lines = _split_lines(text, start)
    if not lines or lines[0][0] != "---":
        return Frontmatter(None, text, 0)
    for index in range(1, len(lines)):
        line_text, line_end = lines[index]
        if line_text == "---":
            block = [_Line(t, no) for no, (t, _) in enumerate(lines[1:index], start=2)]
            data = _Parser(block, file).parse()
            return Frontmatter(data, text[line_end:], line_end)
    raise FrontmatterError("frontmatter is not closed: no '---' line after the opening one", 1, file)


def _split_lines(text: str, start: int) -> list[tuple[str, int]]:
    """(line without ending, offset just past its ending) for each line; accepts LF and CRLF."""
    result = []
    pos = start
    while pos < len(text):
        end = text.find("\n", pos)
        stop = len(text) if end == -1 else end
        after = len(text) if end == -1 else end + 1
        line = text[pos:stop]
        result.append((line[:-1] if line.endswith("\r") else line, after))
        pos = after
    return result


def _is_blank(line: _Line) -> bool:
    return line.text.strip(" \t") == ""


def _is_comment(line: _Line) -> bool:
    return line.text.lstrip(" \t").startswith("#")


def _is_list_item(content: str) -> bool:
    return content == "-" or content.startswith("- ")


def _strip_comment(value: str) -> str:
    match = re.search(r"\s#", value)
    return (value[: match.start()] if match else value).rstrip(" \t")


def _resolve(plain: str) -> Any:
    if plain in _TRUE:
        return True
    if plain in _FALSE:
        return False
    if plain in _NULL:
        return None
    return plain


class _Parser:
    def __init__(self, lines: list[_Line], file: str | None):
        self.lines = lines
        self.i = 0
        self.file = file

    # -- helpers ---------------------------------------------------------------------------

    def fail(self, reason: str, line: int):
        raise FrontmatterError(reason, line, self.file)

    def indent_of(self, line: _Line) -> int:
        rest = line.text.lstrip(" ")
        if rest.startswith("\t"):
            self.fail("tab used for indentation; indent with spaces", line.no)
        return len(line.text) - len(rest)

    def skip_ignorable(self) -> None:
        while self.i < len(self.lines) and (_is_blank(self.lines[self.i]) or _is_comment(self.lines[self.i])):
            self.i += 1

    def peek(self) -> _Line | None:
        return self.lines[self.i] if self.i < len(self.lines) else None

    # -- structure -------------------------------------------------------------------------

    def parse(self) -> dict[str, Any]:
        return self.parse_map(0)

    def parse_map(self, indent: int) -> dict[str, Any]:
        result: dict[str, Any] = {}
        while True:
            self.skip_ignorable()
            line = self.peek()
            if line is None:
                return result
            ind = self.indent_of(line)
            if ind < indent:
                return result
            if ind > indent:
                self.fail("unexpected indentation", line.no)
            content = line.text[ind:]
            if content.startswith("%"):
                self.fail("directives (%...) are not supported", line.no)
            if content == "..." or content.startswith("... "):
                self.fail("document markers (...) are not supported", line.no)
            if _is_list_item(content):
                self.fail("a list item where a key was expected", line.no)
            key, rest = self.split_key(content, line.no)
            if key in result:
                self.fail(f'duplicate key "{key}"', line.no)
            self.i += 1
            result[key] = self.parse_value(rest.strip(" "), indent, line.no)

    def split_key(self, content: str, no: int) -> tuple[str, str]:
        if content[0] in "\"'":
            self.fail("quoted keys are not supported", no)
        if content.startswith("? "):
            self.fail("complex keys (? ...) are not supported", no)
        match = _KEY_COLON.search(content)
        if match is None:
            self.fail('expected "key: value"', no)
        key = content[: match.start()].rstrip(" ")
        if not _KEY.match(key):
            self.fail(f'unsupported key "{key}": keys must be plain words (letters, digits, _ . / -)', no)
        return key, content[match.end():]

    def parse_value(self, value: str, parent_indent: int, no: int) -> Any:
        if value == "" or value.startswith("#"):
            return self.parse_nested(parent_indent)
        first = value[0]
        if first in "|>":
            return self.parse_block_scalar(value, parent_indent, no)
        if first == "[":
            return self.parse_flow_list(value, no)
        if first == "{":
            self.fail("flow maps ({...}) are not supported; use an indented map", no)
        if first in "\"'":
            result, end = self.scan_quoted(value, 0, no)
            self.check_after(value[end:], no, "after the closing quote")
            return result
        return self.parse_plain(value, parent_indent, no)

    def parse_nested(self, parent_indent: int) -> Any:
        self.skip_ignorable()
        line = self.peek()
        if line is None:
            return None
        ind = self.indent_of(line)
        is_item = _is_list_item(line.text[ind:])
        if ind > parent_indent:
            return self.parse_list(ind) if is_item else self.parse_map(ind)
        if ind == parent_indent and is_item:
            return self.parse_list(ind)
        return None

    def parse_list(self, indent: int) -> list[Any]:
        items: list[Any] = []
        while True:
            self.skip_ignorable()
            line = self.peek()
            if line is None:
                return items
            ind = self.indent_of(line)
            if ind < indent:
                return items
            if ind > indent:
                self.fail("unexpected indentation", line.no)
            content = line.text[ind:]
            if not _is_list_item(content):
                return items
            item = content[1:].strip(" ")
            if item == "" or item.startswith("#"):
                self.fail("empty list items and blocks inside lists are not supported", line.no)
            if _is_list_item(item) or item.startswith("["):
                self.fail("nested lists are not supported", line.no)
            if item.startswith("{"):
                self.fail("flow maps ({...}) are not supported", line.no)
            if item[0] in "|>":
                self.fail("block scalars inside lists are not supported", line.no)
            if item[0] not in "\"'" and _KEY_COLON.search(item):
                self.fail("a list of maps is not supported; lists may only hold scalars", line.no)
            self.i += 1
            if item[0] in "\"'":
                value, end = self.scan_quoted(item, 0, line.no)
                self.check_after(item[end:], line.no, "after the closing quote")
                items.append(value)
            else:
                items.append(self.parse_plain(item, indent, line.no))

    # -- scalars ---------------------------------------------------------------------------

    def check_plain_start(self, value: str, no: int) -> None:
        first = value[0]
        if first == "&":
            self.fail("anchors (&name) are not supported", no)
        if first == "*":
            self.fail("aliases (*name) are not supported", no)
        if first == "!":
            self.fail("tags (!tag) are not supported", no)
        if first in "@`%,]}":
            self.fail(f'"{first}" is reserved in YAML and cannot start a plain value; quote the value', no)
        if _is_list_item(value):
            self.fail("a list must start on the next line, as indented '- item' lines", no)
        if value.startswith("? ") or value.startswith(": "):
            self.fail("complex keys are not supported", no)

    def check_plain_text(self, value: str, no: int) -> None:
        if ": " in value or value.endswith(":"):
            self.fail('a plain value cannot contain ": " or end with ":"; quote the value', no)

    def parse_plain(self, value: str, parent_indent: int, no: int) -> Any:
        self.check_plain_start(value, no)
        first = _strip_comment(value)
        self.check_plain_text(first, no)
        folded = first
        continued = False
        blanks = 0
        j = self.i
        while j < len(self.lines):
            line = self.lines[j]
            if _is_blank(line):
                blanks += 1
                j += 1
                continue
            if _is_comment(line):
                break
            ind = self.indent_of(line)
            if ind <= parent_indent:
                break
            content = _strip_comment(line.text[ind:])
            if _is_list_item(content):
                self.fail("a list item inside a plain value; quote the value or give the list its own key", line.no)
            self.check_plain_text(content, line.no)
            folded += ("\n" * blanks if blanks else " ") + content
            continued = True
            blanks = 0
            j += 1
            self.i = j
        return folded if continued else _resolve(first)

    def scan_quoted(self, text: str, pos: int, no: int) -> tuple[str, int]:
        """Reads the quoted scalar starting at text[pos]; returns (value, index after the quote)."""
        quote = text[pos]
        out: list[str] = []
        k = pos + 1
        while k < len(text):
            ch = text[k]
            if quote == "'":
                if ch == "'":
                    if text[k + 1 : k + 2] == "'":
                        out.append("'")
                        k += 2
                        continue
                    return "".join(out), k + 1
            else:
                if ch == "\\":
                    nxt = text[k + 1 : k + 2]
                    if nxt in _ESCAPES:
                        out.append(_ESCAPES[nxt])
                        k += 2
                        continue
                    if nxt == "u":
                        digits = text[k + 2 : k + 6]
                        if len(digits) == 4 and all(c in string.hexdigits for c in digits):
                            out.append(chr(int(digits, 16)))
                            k += 6
                            continue
                        self.fail("invalid \\u escape: expected four hex digits", no)
                    self.fail(f'unsupported escape "\\{nxt}" in a double-quoted value', no)
                if ch == '"':
                    return "".join(out), k + 1
            out.append(ch)
            k += 1
        self.fail("missing closing quote; quoted values must fit on one line", no)

    def check_after(self, rest: str, no: int, where: str) -> None:
        if rest.strip(" \t") and not re.match(r"[ \t]+#", rest):
            self.fail(f"unexpected text {where}", no)

    def parse_flow_list(self, value: str, no: int) -> list[Any]:
        items: list[Any] = []
        k = 1

        def skip_spaces(pos: int) -> int:
            while pos < len(value) and value[pos] in " \t":
                pos += 1
            return pos

        k = skip_spaces(k)
        if k < len(value) and value[k] == "]":
            self.check_after(value[k + 1 :], no, "after the closing ]")
            return items
        while True:
            k = skip_spaces(k)
            if k >= len(value):
                self.fail("a flow list must close on the same line", no)
            ch = value[k]
            if ch == "[":
                self.fail("nested lists are not supported", no)
            if ch == "{":
                self.fail("flow maps ({...}) are not supported", no)
            if ch in "\"'":
                item, k = self.scan_quoted(value, k, no)
                items.append(item)
            else:
                end = k
                while end < len(value) and value[end] not in ",]":
                    end += 1
                segment = value[k:end].strip(" \t")
                if segment == "":
                    self.fail("empty item in a flow list", no)
                if "[" in segment or "{" in segment:
                    self.fail("nested lists are not supported", no)
                self.check_plain_start(segment, no)
                self.check_plain_text(segment, no)
                items.append(_resolve(segment))
                k = end
            k = skip_spaces(k)
            if k >= len(value):
                self.fail("a flow list must close on the same line", no)
            if value[k] == ",":
                k += 1
                continue
            if value[k] == "]":
                self.check_after(value[k + 1 :], no, "after the closing ]")
                return items
            self.fail("expected ',' or ']' in a flow list", no)

    def parse_block_scalar(self, header: str, parent_indent: int, no: int) -> str:
        match = _BLOCK_HEADER.match(header)
        if match is None:
            if re.match(r"[|>][+-]?\d|[|>]\d", header):
                self.fail("explicit indentation indicators (like |2) are not supported", no)
            self.fail("invalid block scalar header; use |, |-, |+, >, >- or >+", no)
        style, chomp = match.groups()

        raw: list[str] = []
        content_indent: int | None = None
        j = self.i
        while j < len(self.lines):
            line = self.lines[j]
            if _is_blank(line):
                raw.append("")
                j += 1
                continue
            ind = len(line.text) - len(line.text.lstrip(" "))
            if content_indent is None:
                if ind <= parent_indent:
                    break
                content_indent = ind
            if ind < content_indent:
                break
            raw.append(line.text[content_indent:])
            j += 1
        self.i = j

        trailing = 0
        while raw and raw[-1] == "":
            raw.pop()
            trailing += 1
        if not raw:
            return "\n" * trailing if chomp == "+" else ""

        if style == "|":
            text = "\n".join(raw)
        else:
            parts: list[str] = []
            previous: str | None = None
            empties = 0
            for line in raw:
                if line == "":
                    empties += 1
                    continue
                if previous is None:
                    parts.append("\n" * empties + line)
                elif not previous.startswith(" ") and not line.startswith(" "):
                    parts.append(("\n" * empties if empties else " ") + line)
                else:
                    parts.append("\n" + "\n" * empties + line)
                previous = line
                empties = 0
            text = "".join(parts)

        if chomp == "-":
            return text
        if chomp == "+":
            return text + "\n" + "\n" * trailing
        return text + "\n"
