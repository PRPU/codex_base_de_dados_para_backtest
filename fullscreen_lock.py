#!/usr/bin/env python3
"""Tela de bloqueio em fullscreen com contador regressivo.

Uso:
    python3 fullscreen_lock.py 10
"""

from __future__ import annotations

import sys
import tkinter as tk
from typing import Optional

DEFAULT_SECONDS = 10
MIN_SECONDS = 1


def parse_seconds(argv: list[str]) -> int:
    """Lê segundos de argv com fallback seguro."""
    if len(argv) < 2:
        return DEFAULT_SECONDS

    try:
        seconds = int(argv[1])
    except (TypeError, ValueError):
        return DEFAULT_SECONDS

    if seconds < MIN_SECONDS:
        return DEFAULT_SECONDS

    return seconds


def run_gui_lock(total_seconds: int) -> int:
    root = tk.Tk()
    root.configure(bg="black")
    root.title("Transição")

    # Tentativas de bloqueio/foco para manter-se acima de outras janelas.
    root.attributes("-fullscreen", True)
    root.attributes("-topmost", True)
    root.overrideredirect(True)
    root.config(cursor="none")
    root.focus_set()
    root.grab_set()

    root.protocol("WM_DELETE_WINDOW", lambda: None)

    frame = tk.Frame(root, bg="black")
    frame.pack(expand=True, fill="both")

    title_label = tk.Label(
        frame,
        text="Transição em andamento",
        fg="white",
        bg="black",
        font=("Helvetica", 48, "bold"),
    )
    title_label.pack(pady=(0, 30))

    countdown_label = tk.Label(
        frame,
        text="",
        fg="white",
        bg="black",
        font=("Helvetica", 36),
    )
    countdown_label.pack()

    def swallow_event(_event: Optional[tk.Event] = None) -> str:
        return "break"

    # Bloqueia atalhos comuns de fechamento/escape da janela.
    for sequence in (
        "<Escape>",
        "<Alt-F4>",
        "<Alt-Tab>",
        "<Control-Escape>",
        "<Command-Tab>",
        "<Command-Shift-Tab>",
        "<Command-q>",
        "<Command-w>",
        "<Control-w>",
        "<Control-q>",
    ):
        root.bind_all(sequence, swallow_event)

    state = {"remaining": total_seconds}

    def keep_focus() -> None:
        try:
            root.lift()
            root.attributes("-topmost", True)
            root.focus_force()
        except tk.TclError:
            return
        root.after(500, keep_focus)

    def tick() -> None:
        remaining = state["remaining"]
        second_word = "segundo" if remaining == 1 else "segundos"
        countdown_label.config(text=f"Aguarde {remaining} {second_word}")

        if remaining <= 0:
            root.destroy()
            return

        state["remaining"] = remaining - 1
        root.after(1000, tick)

    keep_focus()
    tick()

    root.mainloop()
    return 0


def main() -> int:
    seconds = parse_seconds(sys.argv)

    try:
        return run_gui_lock(seconds)
    except tk.TclError as exc:
        print(f"Erro ao iniciar interface gráfica: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
