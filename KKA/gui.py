import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import threading
from main import run_all

def run_solver_thread():
    threading.Thread(target=run_solver, daemon=True).start()


def run_solver():
    start = entry_start.get().strip().lower()
    goal = entry_goal.get().strip().lower()
    level_label = combo_level.get().strip().lower()

    level_map = {
        "easy (5 huruf)": ("easy", 5),
        "medium (6 huruf)": ("medium", 6),
        "hard (7-8 huruf)": ("hard", [7, 8])
    }

    if level_label not in level_map:
        messagebox.showerror("Error", "Level tidak valid!")
        return

    level, valid_length = level_map[level_label]

    if not start or not goal:
        messagebox.showerror("Error", "Isi kolom Start dan Goal terlebih dahulu!")
        return

    if isinstance(valid_length, int):
        if len(start) != valid_length or len(goal) != valid_length:
            messagebox.showerror(
                "Error",
                f"Level {level_label.title()} hanya menerima kata dengan {valid_length} huruf!"
            )
            return
    else:  
        if len(start) not in valid_length or len(goal) not in valid_length:
            messagebox.showerror(
                "Error",
                f"Level {level_label.title()} hanya menerima kata dengan 7 atau 8 huruf!"
            )
            return
        
    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, "🔍 Menjalankan Word Ladder Solver...\n", "info")
    progress.start()

    try:
        results = run_all(start, goal, level, save_csv=True)
        progress.stop()

        if not results:
            output_box.insert(tk.END, "\n❌ Tidak ditemukan jalur!\n", "error")
        else:
            for algo, path, cost, expanded, t, mem in results:
                output_box.insert(tk.END, f"\n⚙️ {algo}\n", "header")
                output_box.insert(tk.END, f"  Path     : {' → '.join(path)}\n", "normal")
                output_box.insert(tk.END, f"  Cost     : {cost}\n", "normal")
                output_box.insert(tk.END, f"  Expanded : {expanded}\n", "normal")
                output_box.insert(tk.END, f"  Time     : {t:.6f} s\n", "normal")
                output_box.insert(tk.END, f"  Memory   : {mem:.4f} MB\n", "normal")
                output_box.insert(tk.END, "─" * 60 + "\n", "divider")

            output_box.insert(tk.END, "\n✅ Hasil juga disimpan di 'results.csv'\n", "success")

    except Exception as e:
        progress.stop()
        messagebox.showerror("Error", f"Gagal menjalankan solver:\n{e}")


def clear_output():
    output_box.delete("1.0", tk.END)


def exit_app():
    root.destroy()


root = tk.Tk()
root.title("🧩 Word Ladder Solver")
root.geometry("820x670")
root.configure(bg="#f4f6f8")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")

primary_color = "#0078D7"
secondary_bg = "#ffffff"
text_color = "#333333"

style.configure("TLabel", background="#f4f6f8", foreground=text_color, font=("Segoe UI", 11))
style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
style.map("TButton", background=[("active", "#e1f0ff")])
style.configure("TCombobox", fieldbackground=secondary_bg, background=secondary_bg, foreground=text_color)
style.configure("Card.TFrame", background=secondary_bg, relief="solid", borderwidth=1)

header = ttk.Label(root, text="✨ Word Ladder Solver ✨", font=("Segoe UI", 20, "bold"),
                   foreground=primary_color, background="#f4f6f8")
header.pack(pady=(20, 10))

subtitle = ttk.Label(root, text="Visualisasi Algoritma: BFS • GBFS • A*", 
                     font=("Segoe UI", 11, "italic"), foreground="#666", background="#f4f6f8")
subtitle.pack(pady=(0, 20))

card = ttk.Frame(root, style="Card.TFrame", padding=20)
card.pack(padx=30, fill="x")

form = ttk.Frame(card)
form.pack(pady=10)

ttk.Label(form, text="📘 Level:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
combo_level = ttk.Combobox(form, 
    values=["Easy (5 Huruf)", "Medium (6 Huruf)", "Hard (7-8 Huruf)"], 
    state="readonly", width=22)
combo_level.grid(row=0, column=1, padx=5, pady=5)
combo_level.current(0)

ttk.Label(form, text="🧩 Start Word:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
entry_start = ttk.Entry(form, width=25)
entry_start.grid(row=1, column=1, padx=5, pady=5)

ttk.Label(form, text="🎯 Goal Word:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
entry_goal = ttk.Entry(form, width=25)
entry_goal.grid(row=2, column=1, padx=5, pady=5)

# --- Buttons ---
btn_frame = ttk.Frame(card)
btn_frame.pack(pady=10)

btn_run = ttk.Button(btn_frame, text="🚀 Jalankan Solver", command=run_solver_thread)
btn_run.grid(row=0, column=0, padx=10)

btn_clear = ttk.Button(btn_frame, text="🧹 Bersihkan", command=clear_output)
btn_clear.grid(row=0, column=1, padx=10)

btn_exit = ttk.Button(btn_frame, text="❌ Keluar", command=exit_app)
btn_exit.grid(row=0, column=2, padx=10)

progress = ttk.Progressbar(card, mode="indeterminate", length=350)
progress.pack(pady=15)

output_label = ttk.Label(root, text="📜 Output:", font=("Segoe UI", 11, "bold"), background="#f4f6f8")
output_label.pack(anchor="w", padx=35, pady=(15, 5))

output_box = ScrolledText(root, wrap=tk.WORD, width=90, height=20, font=("Consolas", 10),
                          bg="#ffffff", fg="#222", insertbackground="black", relief="solid", borderwidth=1)
output_box.pack(padx=30, pady=5)

output_box.tag_config("header", foreground=primary_color, font=("Consolas", 10, "bold"))
output_box.tag_config("info", foreground="#0088cc")
output_box.tag_config("normal", foreground="#222")
output_box.tag_config("success", foreground="#008000")
output_box.tag_config("error", foreground="#cc0000")
output_box.tag_config("divider", foreground="#aaaaaa")


root.mainloop()
