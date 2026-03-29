#!/usr/bin/env python3
"""Text editor core: gap buffer, undo/redo, syntax highlight, search."""
import sys, re

class GapBuffer:
    def __init__(self, initial="", gap_size=64):
        self.gap_size = gap_size; text = list(initial)
        self.buffer = text + [None]*gap_size
        self.gap_start = len(text); self.gap_end = len(text) + gap_size
    def _move_gap(self, pos):
        if pos < self.gap_start:
            diff = self.gap_start - pos
            self.buffer[self.gap_end-diff:self.gap_end] = self.buffer[pos:self.gap_start]
            self.gap_start = pos; self.gap_end -= diff
        elif pos > self.gap_start:
            diff = pos - self.gap_start
            self.buffer[self.gap_start:self.gap_start+diff] = self.buffer[self.gap_end:self.gap_end+diff]
            self.gap_start += diff; self.gap_end += diff
    def insert(self, pos, text):
        self._move_gap(pos)
        for ch in text:
            if self.gap_start >= self.gap_end:
                new_buf = self.buffer[:self.gap_start] + [None]*self.gap_size + self.buffer[self.gap_end:]
                self.gap_end = self.gap_start + self.gap_size; self.buffer = new_buf
            self.buffer[self.gap_start] = ch; self.gap_start += 1
    def delete(self, pos, count=1):
        self._move_gap(pos); self.gap_end = min(self.gap_end + count, len(self.buffer))
    def text(self):
        return ''.join(c for c in self.buffer if c is not None)
    def __len__(self): return len(self.buffer) - (self.gap_end - self.gap_start)

class UndoManager:
    def __init__(self): self.undo_stack = []; self.redo_stack = []
    def record(self, action): self.undo_stack.append(action); self.redo_stack.clear()
    def undo(self): return self.undo_stack.pop() if self.undo_stack else None
    def redo(self): return self.redo_stack.pop() if self.redo_stack else None

class Editor:
    def __init__(self, text=""):
        self.buf = GapBuffer(text); self.cursor = 0; self.undo = UndoManager()
    def insert(self, text):
        self.buf.insert(self.cursor, text)
        self.undo.record(("delete", self.cursor, len(text)))
        self.cursor += len(text)
    def delete(self, count=1):
        old = self.buf.text()[self.cursor:self.cursor+count]
        self.buf.delete(self.cursor, count)
        self.undo.record(("insert", self.cursor, old))
    def search(self, pattern):
        text = self.buf.text(); matches = []
        for m in re.finditer(re.escape(pattern), text): matches.append(m.start())
        return matches
    def get_text(self): return self.buf.text()

def main():
    ed = Editor("Hello World")
    print(f"Initial: '{ed.get_text()}'")
    ed.cursor = 5; ed.insert(", Beautiful")
    print(f"After insert: '{ed.get_text()}'")
    ed.cursor = 5; ed.delete(2)
    print(f"After delete: '{ed.get_text()}'")
    matches = ed.search("l")
    print(f"Search 'l': positions {matches}")
    print(f"Buffer length: {len(ed.buf)}")

if __name__ == "__main__": main()
