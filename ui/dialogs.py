# SPDX-License-Identifier: GPL-3.0-or-later

import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

def show_warning(message: str, parent=None) -> None:
    messagebox.showwarning("Safety validation", message, parent=parent)

def show_report(lesson, metrics, player_name="Controller", parent=None) -> None:
    accuracy = round(100 * metrics.clearances_transmitted / max(1, metrics.clearances_attempted))
    messagebox.showinfo("Lesson report", f"LESSON COMPLETE\n{player_name} — {lesson.title}\n\n"
                        f"Clearance accuracy: {accuracy}%\nSafety: PASS\nTraffic awareness: GOOD\n"
                        f"Unsafe commands prevented: {metrics.unsafe_clearances_prevented}\n"
                        f"Instructor interventions: {metrics.instructor_interventions}\n\n"
                        "Blaze: Good. You checked the situation before transmitting.", parent=parent)


def show_shift_debrief(parent, title, summary, timeline, retry_label):
    dialog = tk.Toplevel(parent)
    dialog.title(f"{title} debrief")
    dialog.transient(parent)
    body = ScrolledText(dialog, width=58, height=16, wrap="word", padx=8, pady=8)
    body.pack(fill="both", expand=True, padx=8, pady=8)
    events = "\n".join(timeline) if timeline else "No events recorded."
    body.insert("1.0", f"{summary}\n\nTimeline (simulation time)\n{events}")
    body.configure(state="disabled")
    buttons = tk.Frame(dialog)
    buttons.pack(fill="x", padx=8, pady=(0, 8))
    retry = False

    def choose_retry():
        nonlocal retry
        retry = True
        dialog.destroy()

    tk.Button(buttons, text=retry_label, command=choose_retry).pack(side="left")
    close = tk.Button(buttons, text="Close", command=dialog.destroy)
    close.pack(side="right")
    dialog.bind("<Escape>", lambda event: dialog.destroy())
    dialog.grab_set()
    close.focus_set()
    parent.wait_window(dialog)
    return retry
