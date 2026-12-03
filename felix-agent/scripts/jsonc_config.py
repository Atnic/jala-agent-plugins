"""Small JSONC object editor: retain source outside the members being changed."""

import json
import re

from runtime import FelixError

TOKEN = re.compile(r'\s+|//[^\r\n]*|/\*[\s\S]*?\*/|"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null|[{}\[\],:]')
MISSING = object()


class Document:
    def __init__(self, raw):
        try:
            self.text = raw.decode('utf-8') if raw else '{}\n'
            tokens, offset = [], 0
            for match in TOKEN.finditer(self.text):
                if match.start() != offset:
                    raise ValueError()
                offset = match.end()
                value = match.group()
                if not (value.isspace() or value.startswith(('//', '/*'))):
                    tokens.append((value, match.start(), match.end()))
            if offset != len(self.text):
                raise ValueError()
            self.tokens, self.index, self.objects, self.spans = tokens, 0, {}, {}
            self.value = self.parse(())
            if self.index != len(tokens) or not isinstance(self.value, dict):
                raise ValueError()
        except (ValueError, IndexError, UnicodeError, RecursionError):
            raise FelixError('OpenCode config must be a valid JSON/JSONC object with unique keys. It was left unchanged.') from None

    def take(self, expected=None):
        token = self.tokens[self.index]
        if expected is not None and token[0] != expected:
            raise ValueError()
        self.index += 1
        return token

    def parse(self, path):
        token, start, end = self.take()
        if token in ('{', '['):
            is_object = token == '{'
            closing = '}' if is_object else ']'
            value = {} if is_object else []
            members = []
            while self.tokens[self.index][0] != closing:
                member_start = self.tokens[self.index][1]
                if is_object:
                    key_token = self.take()[0]
                    if not key_token.startswith('"'):
                        raise ValueError()
                    key = json.loads(key_token)
                    if key in value:
                        raise ValueError()
                    self.take(':')
                else:
                    key = len(value)
                item = self.parse(path + (key,))
                if is_object:
                    value[key] = item
                else:
                    value.append(item)
                member_end = self.spans[path + (key,)][1]
                comma = None
                if self.tokens[self.index][0] == ',':
                    comma = self.take()
                members.append((key, member_start, member_end, comma))
                if comma is None:
                    break
            _, close_start, end = self.take(closing)
            if is_object:
                self.objects[path] = (start, close_start, members)
        else:
            value = json.loads(token)
        self.spans[path] = (start, end)
        return value

    def get(self, path):
        value = self.value
        for key in path:
            if not isinstance(value, dict):
                raise FelixError('OpenCode configuration has an incompatible object. It was left unchanged.')
            if key not in value:
                return MISSING
            value = value[key]
        return value

    def edit(self, path, value=MISSING):
        parent_path, key = path[:-1], path[-1]
        parent = self.get(parent_path)
        if parent is MISSING:
            if value is MISSING:
                return self
            return self.edit(parent_path, {key: value})
        if not isinstance(parent, dict):
            raise FelixError('OpenCode configuration has an incompatible object. It was left unchanged.')
        start, close, members = self.objects[parent_path]
        if key in parent:
            if value is not MISSING:
                a, b = self.spans[path]
                replacement = json.dumps(value, ensure_ascii=False, indent=2)
            else:
                index = list(parent).index(key)
                _, a, b, comma = members[index]
                replacement = ''
                if comma:
                    b = comma[2]
                elif index:
                    # Remove the separator separately so intervening comments survive.
                    separator = members[index - 1][3]
                    text = self.text[:a] + self.text[b:]
                    text = text[:separator[1]] + text[separator[2]:]
                    return Document(text.encode())
        elif value is MISSING:
            return self
        else:
            # Insert before the closing brace, retaining all existing comments and members.
            a = b = close
            replacement = '\n' + json.dumps(key) + ': ' + json.dumps(value, ensure_ascii=False, indent=2) + '\n'
            if members and members[-1][3] is None:
                comma_at = members[-1][2]
                text = self.text[:comma_at] + ',' + self.text[comma_at:]
                return Document(text.encode()).edit(path, value)
        return Document((self.text[:a] + replacement + self.text[b:]).encode())

    def bytes(self):
        return self.text.encode('utf-8')
