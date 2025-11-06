import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageFilter
import sqlite3, random, os

# ---------------- DATABASE SETUP ---------------- #
conn = sqlite3.connect("adaptive_quiz.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    score INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    question TEXT,
    option_a TEXT,
    option_b TEXT,
    option_c TEXT,
    option_d TEXT,
    correct_answer TEXT,
    difficulty TEXT
)
""")

cursor.execute("SELECT COUNT(*) FROM questions")
if cursor.fetchone()[0] == 0:
    questions = [
        ("AI", "Which of these is a branch of Artificial Intelligence?",
         "Machine Learning", "Database Management", "Networking", "Cyber Security", "Machine Learning", "Easy"),
        ("AI", "What does NLP stand for in AI?",
         "Natural Language Processing", "Neural Logic Programming", "Network Learning Program", "None", "Natural Language Processing", "Easy"),
        ("AI", "Which algorithm is used for decision trees?",
         "K-Means", "ID3", "Naive Bayes", "CNN", "ID3", "Medium"),
        ("AI", "What does reinforcement learning focus on?",
         "Supervised Labels", "Reward and Punishment", "Neural Layers", "Data Clustering", "Reward and Punishment", "Medium"),
        ("AI", "Which is an AI search algorithm?",
         "Depth-First Search", "Binary Search", "Quick Sort", "Heap Sort", "Depth-First Search", "Hard"),
        ("AI", "Which is not a type of machine learning?",
         "Supervised", "Reinforcement", "Unsupervised", "Structured", "Structured", "Hard"),
        ("Python", "Which keyword is used to define a function in Python?",
         "func", "def", "function", "lambda", "def", "Easy"),
        ("Python", "What is the output of print(2**3)?",
         "5", "6", "8", "9", "8", "Easy"),
        ("Python", "Which data structure is immutable?",
         "List", "Tuple", "Set", "Dictionary", "Tuple", "Medium"),
        ("Python", "Which library is used for AI/ML in Python?",
         "numpy", "pandas", "scikit-learn", "matplotlib", "scikit-learn", "Medium"),
        ("Python", "What does PEP stand for in Python?",
         "Python Enhancement Proposal", "Program Execution Plan", "Performance Evaluation Protocol", "None", "Python Enhancement Proposal", "Hard"),
        ("Python", "Which of the following is not a core datatype?",
         "Dictionary", "List", "Tuple", "Class", "Class", "Hard")
    ]
    cursor.executemany("""
    INSERT INTO questions (category, question, option_a, option_b, option_c, option_d, correct_answer, difficulty)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, questions)
    conn.commit()

# ---------------- GLOBAL VARIABLES ---------------- #
user = None
score = 0
category = ""
current_question = None
current_difficulty = "Easy"

# ---------------- ROOT WINDOW ---------------- #
root = tk.Tk()
root.title("AI + Python Adaptive Quiz")
root.geometry("900x600")
root.resizable(False, False)

# ---------------- BACKGROUND IMAGE ---------------- #
BG_FILE = r"C:\Users\Kumar Saurav Suman\Downloads\pexels-pixabay-373543.jpg"
if os.path.exists(BG_FILE):
    bg = Image.open(BG_FILE).resize((900, 600))
else:
    bg = Image.new("RGB", (900, 600), "gray")
bg_photo = ImageTk.PhotoImage(bg)
blurred_bg = bg.filter(ImageFilter.GaussianBlur(15))
frost_img = ImageTk.PhotoImage(blurred_bg)

# Base canvas for background (reused for every frame)
canvas = tk.Canvas(root, width=900, height=600, highlightthickness=0)
canvas.pack(fill="both", expand=True)
canvas.create_image(0, 0, image=bg_photo, anchor="nw")

# ---------------- LOGIN PANEL (FROSTED) ---------------- #
frost_canvas = tk.Canvas(root, width=400, height=350, highlightthickness=0)
frost_canvas.place(relx=0.5, rely=0.5, anchor="center")
frost_canvas.create_image(0, 0, image=frost_img, anchor="nw")
frost_canvas.create_rectangle(0, 0, 400, 350, fill="#ffffff", stipple="gray25", outline="")

login_frame = tk.Frame(frost_canvas, bg="#ffffff", padx=25, pady=25)
frost_canvas.create_window(200, 175, window=login_frame)

tk.Label(login_frame, text="🔐 Login / Sign Up", font=("Helvetica", 20, "bold"), bg="#ffffff").pack(pady=(0, 15))
tk.Label(login_frame, text="Username:", font=("Arial", 12), bg="#ffffff").pack(anchor="w")
username_entry = tk.Entry(login_frame, font=("Arial", 12), width=25)
username_entry.pack(pady=(5, 10))
tk.Label(login_frame, text="Password:", font=("Arial", 12), bg="#ffffff").pack(anchor="w")
password_entry = tk.Entry(login_frame, show="*", font=("Arial", 12), width=25)
password_entry.pack(pady=(5, 10))

# ---------------- AUTH FUNCTIONS ---------------- #
def signup():
    u, p = username_entry.get().strip(), password_entry.get().strip()
    if not u or not p:
        messagebox.showerror("Error", "All fields required!")
        return
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (u, p))
        conn.commit()
        messagebox.showinfo("Success", "Account created! Please login.")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists!")

def login():
    global user
    u, p = username_entry.get().strip(), password_entry.get().strip()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
    user = cursor.fetchone()
    if user:
        messagebox.showinfo("Welcome", f"Welcome {u}!")
        frost_canvas.destroy()
        show_category_selection()
    else:
        messagebox.showerror("Error", "Invalid credentials!")

tk.Button(login_frame, text="Login", font=("Arial", 12, "bold"), bg="#6a5acd", fg="white", width=18, command=login).pack(pady=(10, 5))
tk.Button(login_frame, text="Sign Up", font=("Arial", 12, "bold"), bg="#483d8b", fg="white", width=18, command=signup).pack()

# ---------------- CATEGORY FRAME ---------------- #
category_frame = tk.Frame(root, bg="#ffffff", padx=25, pady=25)
def show_category_selection():
    canvas.create_image(0, 0, image=bg_photo, anchor="nw")  # Reinsert background
    category_frame.place(relx=0.5, rely=0.5, anchor="center")
    for widget in category_frame.winfo_children():
        widget.destroy()
    tk.Label(category_frame, text="🧠 Choose a Quiz Category", font=("Helvetica", 20, "bold"), bg="#ffffff").pack(pady=20)
    tk.Button(category_frame, text="🤖 Artificial Intelligence", width=30, height=2, font=("Arial", 14, "bold"),
              bg="#6a5acd", fg="white", command=lambda: start_quiz("AI")).pack(pady=10)
    tk.Button(category_frame, text="🐍 Python Programming", width=30, height=2, font=("Arial", 14, "bold"),
              bg="#483d8b", fg="white", command=lambda: start_quiz("Python")).pack(pady=10)

# ---------------- QUIZ FRAME ---------------- #
quiz_frame = tk.Frame(root, bg="#ffffff", padx=25, pady=25)
question_label = tk.Label(quiz_frame, text="", font=("Helvetica", 18, "bold"), wraplength=600, bg="#ffffff")
question_label.pack(pady=20)
options_var = tk.StringVar()
option_buttons = []
for _ in range(4):
    rb = tk.Radiobutton(quiz_frame, text="", variable=options_var, value="", font=("Arial", 14),
                        indicatoron=0, width=40, bg="#f5f5f5", selectcolor="#6a5acd", pady=5)
    rb.pack(pady=5)
    option_buttons.append(rb)
score_label = tk.Label(quiz_frame, text="Score: 0", font=("Arial", 14, "bold"), bg="#ffffff")
score_label.pack(pady=10)

def get_next_difficulty(is_correct):
    global current_difficulty
    if is_correct:
        current_difficulty = "Medium" if current_difficulty == "Easy" else "Hard"
    else:
        current_difficulty = "Medium" if current_difficulty == "Hard" else "Easy"
    return current_difficulty

def load_question():
    global current_question
    canvas.create_image(0, 0, image=bg_photo, anchor="nw")  # Ensure background shows
    cursor.execute("SELECT * FROM questions WHERE category=? AND difficulty=?", (category, current_difficulty))
    questions = cursor.fetchall()
    if not questions:
        messagebox.showinfo("End", "No more questions in this category.")
        quiz_frame.place_forget()
        category_frame.place(relx=0.5, rely=0.5, anchor="center")
        return
    current_question = random.choice(questions)
    question_label.config(text=current_question[2])
    opts = [current_question[3], current_question[4], current_question[5], current_question[6]]
    random.shuffle(opts)
    for i, btn in enumerate(option_buttons):
        btn.config(text=opts[i], value=opts[i])
    options_var.set(None)

def submit_answer():
    global score
    selected = options_var.get()
    if not selected:
        messagebox.showwarning("Select", "Please choose an answer!")
        return
    correct = current_question[7]
    is_correct = (selected == correct)
    if is_correct:
        score += 1
        messagebox.showinfo("Result", "✅ Correct!")
    else:
        messagebox.showerror("Result", f"❌ Wrong! Correct: {correct}")
    score_label.config(text=f"Score: {score}")
    get_next_difficulty(is_correct)
    load_question()

tk.Button(quiz_frame, text="Submit", font=("Arial", 14, "bold"), bg="#6a5acd", fg="white", command=submit_answer).pack(pady=15)

def start_quiz(cat):
    global category, score, current_difficulty
    category = cat
    score = 0
    current_difficulty = "Easy"
    category_frame.place_forget()
    quiz_frame.place(relx=0.5, rely=0.5, anchor="center")
    load_question()

# ---------------- RUN APP ---------------- #
root.mainloop()
