import os, random, time
import ast, operator as op, re, sys

OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv,
       ast.Gt: op.gt, ast.Lt: op.lt, ast.GtE: op.ge, ast.LtE: op.le,
       ast.Eq: op.eq, ast.NotEq: op.ne}
variables = {}

import math

now = time.localtime
FUNCS = {
 "abs": abs, "round": round, "min": min, "max": max, "int": int, "float": float,
 "sqrt": math.sqrt, "floor": math.floor, "ceil": math.ceil, "sin": math.sin,
 "cos": math.cos, "tan": math.tan, "log": math.log, "log10": math.log10, "exp": math.exp,
 "mod": lambda a, b: a % b, "sign": lambda a: (a > 0) - (a < 0),
 "clamp": lambda a, lo, hi: max(lo, min(a, hi)),
 "average": lambda *a: sum(a) / len(a), "total": lambda *a: sum(a),
 "text": str, "len": len, "big": str.upper, "small": str.lower, "title": str.title,
 "reverse": lambda t: t[::-1], "replace": str.replace, "count": str.count,
 "find": str.find, "starts": str.startswith, "ends": str.endswith,
 "contains": lambda t, part: part in t, "trim": str.strip,
 "left": lambda t, n: t[:n], "right": lambda t, n: t[-n:] if n else "",
 "dice": lambda: random.randint(1, 6),
 "flip": lambda: random.choice(["heads", "tails"]),
 "rand": random.random,
 "year": lambda: now().tm_year, "month": lambda: now().tm_mon, "day": lambda: now().tm_mday,
 "hour": lambda: now().tm_hour, "minute": lambda: now().tm_min, "second": lambda: now().tm_sec,
 "weekday": lambda: time.strftime("%A"),
}

def small_number(n):
    if not 0 <= n <= 100: raise ValueError("factorial needs 0 to 100")
    return math.factorial(n)

# version 5
FUNCS.update({
 "double": lambda a: a * 2, "half": lambda a: a / 2, "square": lambda a: a * a,
 "cube": lambda a: a * a * a, "next": lambda a: a + 1, "prev": lambda a: a - 1,
 "even": lambda a: a % 2 == 0, "odd": lambda a: a % 2 == 1,
 "positive": lambda a: a > 0, "negative": lambda a: a < 0,
 "percent": lambda part, all_: part * 100 / all_,
 "distance": lambda a, b, c, d: math.hypot(c - a, d - b),
 "pi": lambda: math.pi, "tau": lambda: math.tau, "degrees": math.degrees,
 "radians": math.radians, "factorial": small_number, "gcd": math.gcd,
 "lcm": math.lcm, "root": lambda a, n: a ** (1 / n),
 "capital": str.capitalize, "swap": str.swapcase, "words": lambda t: len(t.split()),
 "first_word": lambda t: t.split()[0], "last_word": lambda t: t.split()[-1],
 "letter": lambda t, n: t[n - 1], "times": lambda t, n: t * min(n, 1000),
 "is_number": str.isdigit, "is_word": str.isalpha,
 "middle": lambda t: t[len(t) // 2], "pad_left": str.rjust, "pad_right": str.ljust,
 "initials": lambda t: "".join(w[0].upper() for w in t.split()),
 "join": lambda a, b: str(a) + str(b), "remove": lambda t, part: t.replace(part, ""),
 "both": lambda a, b: bool(a and b), "either": lambda a, b: bool(a or b),
 "opposite": lambda a: not a, "pick": lambda *a: random.choice(a),
 "choose_if": lambda test, a, b: a if test else b,
 "between": lambda a, lo, hi: lo <= a <= hi,
 "dice20": lambda: random.randint(1, 20), "randint": random.randint,
 "shuffle": lambda t: "".join(random.sample(t, len(t))),
 "chance": lambda percent: random.random() * 100 < percent,
 "km_miles": lambda a: a * 0.621371, "miles_km": lambda a: a / 0.621371,
 "c_f": lambda c: c * 9 / 5 + 32, "f_c": lambda f: (f - 32) * 5 / 9,
 "min_sec": lambda m: m * 60,
})

def calc(node):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS:
        return FUNCS[node.func.id](*[calc(x) for x in node.args])
    if isinstance(node, ast.Constant): return node.value
    if isinstance(node, ast.Name): return variables[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub): return -calc(node.operand)
    if isinstance(node, ast.BinOp): return OPS[type(node.op)](calc(node.left), calc(node.right))
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        return OPS[type(node.ops[0])](calc(node.left), calc(node.comparators[0]))
    raise ValueError("I don't understand this expression")

def value(text):
    return calc(ast.parse(text.strip(), mode="eval").body)

def fill(text):
    return re.sub(r"\{(\w+)\}", lambda m: str(variables.get(m[1], m[0])), text)

commands = {}


# command: number of things it needs
EXTRA = {"random": 3, "wait": 1, "clear": 0, "beep": 0, "color": 1, "choose": 2,
         "add": 2, "upper": 1, "lower": 1, "length": 2, "today": 1, "create": 1,
         "write": 2, "read": 2, "list": 0, "window": 2, "circle": 4,
         "box": 5, "text": 3, "show": 0, "player": 4, "coin": 3,
         "enemy": 3, "gameover": 0, "background": 1, "line": 5, "win": 1}
COLORS = {"red": 31, "green": 32, "yellow": 33, "blue": 34, "white": 37}
screen = {}

def safe(name):
    # files stay inside the makfiles folder
    os.makedirs("makfiles", exist_ok=True)
    return os.path.join("makfiles", os.path.basename(name))

def extra(word, rest):
    need = EXTRA[word]
    a = fill(rest).split(" ", need - 1) if need else []
    if len(a) < need: raise ValueError(word + " needs %d things" % need)
    if word == "random": variables[a[0]] = random.randint(int(a[1]), int(a[2]))
    elif word == "wait": time.sleep(float(a[0]))
    elif word == "clear": os.system("cls" if os.name == "nt" else "clear")
    elif word == "beep": print("\a", end="")
    elif word == "color":
        os.system("")
        print("\033[%dm" % COLORS[a[0]], end="")
    elif word == "choose": variables[a[0]] = random.choice(a[1].split(",")).strip()
    elif word == "add": variables[a[0]] += value(a[1])
    elif word == "upper": variables[a[0]] = str(variables[a[0]]).upper()
    elif word == "lower": variables[a[0]] = str(variables[a[0]]).lower()
    elif word == "length": variables[a[0]] = len(str(variables[a[1]]))
    elif word == "today": variables[a[0]] = time.strftime("%d.%m.%Y")
    elif word == "create": open(safe(a[0]), "a").close()
    elif word == "write":
        with open(safe(a[0]), "a", encoding="utf-8") as f: f.write(a[1] + "\n")
    elif word == "read":
        with open(safe(a[1]), encoding="utf-8") as f: variables[a[0]] = f.read()
    elif word == "list":
        safe("x"); print("\n".join(os.listdir("makfiles")))
    elif word == "window":
        import tkinter as tk
        screen["root"] = tk.Tk()
        screen["c"] = tk.Canvas(screen["root"], width=int(a[0]), height=int(a[1]))
        screen["c"].pack()
    elif word == "circle":
        x, y, r = map(int, a[:3])
        screen["c"].create_oval(x - r, y - r, x + r, y + r, fill=a[3])
    elif word == "box":
        x, y, w, h = map(int, a[:4])
        screen["c"].create_rectangle(x, y, x + w, y + h, fill=a[4])
    elif word == "text": screen["c"].create_text(int(a[0]), int(a[1]), text=a[2])
    elif word == "player":
        x, y, size = map(int, a[:3])
        screen["p"] = screen["c"].create_rectangle(x, y, x + size, y + size, fill=a[3])
    elif word == "coin":
        x, y = map(int, a[:2])
        screen.setdefault("coins", []).append(screen["c"].create_oval(x, y, x + 15, y + 15, fill=a[2]))
    elif word == "enemy":
        x, y = map(int, a[:2])
        screen.setdefault("enemies", []).append(screen["c"].create_oval(x, y, x + 20, y + 20, fill=a[2]))
    elif word == "background": screen["c"].config(bg=a[0])
    elif word == "line": screen["c"].create_line(*map(int, a[:4]), fill=a[4])
    elif word == "win": screen["goal"] = int(a[0])
    elif word == "gameover": end_game("Game Over")
    elif word == "show": play()

def end_game(message):
    c = screen["c"]
    screen["over"] = True
    c.create_text(int(c["width"]) // 2, int(c["height"]) // 2, text=message, font=("Arial", 30))

def play():
    c, root = screen["c"], screen["root"]
    variables["score"] = 0
    if "p" in screen:
        width, height = int(c["width"]), int(c["height"])
        label = c.create_text(50, 15, text="Score: 0")
        def move(dx, dy):
            if screen.get("over"): return
            x1, y1, x2, y2 = c.coords(screen["p"])
            dx = max(-x1, min(dx, width - x2))
            dy = max(-y1, min(dy, height - y2))
            c.move(screen["p"], dx, dy)
            touching = c.find_overlapping(*c.coords(screen["p"]))
            for coin in screen.get("coins", []):
                if coin in touching:
                    variables["score"] += 1
                    c.itemconfig(label, text="Score: %d" % variables["score"])
                    x, y = random.randint(0, width - 15), random.randint(30, height - 15)
                    c.coords(coin, x, y, x + 15, y + 15)
                    if variables["score"] >= screen.get("goal", 10**9): end_game("You win!")
        for key, step in {"Left": (-10, 0), "Right": (10, 0), "Up": (0, -10), "Down": (0, 10)}.items():
            root.bind("<%s>" % key, lambda e, st=step: move(*st))
        root.focus_force()
        def chase():
            if screen.get("over") or "p" not in screen: return
            px, py = c.coords(screen["p"])[:2]
            for foe in screen.get("enemies", []):
                x, y = c.coords(foe)[:2]
                c.move(foe, 3 if px > x else -3, 3 if py > y else -3)
                if foe in c.find_overlapping(*c.coords(screen["p"])):
                    end_game("Game Over")
                    return
            root.after(150, chase)
        root.after(1000, chase)
    root.mainloop()
    screen.clear()

def block_end(lines, start):
    depth = 0
    for i in range(start, len(lines)):
        if lines[i].endswith("("): depth += 1
        if lines[i] == ")":
            depth -= 1
            if depth == 0: return i
    raise ValueError("missing ')'")

def run(lines):
    i = 0
    while i < len(lines):
        line = lines[i]
        word, _, rest = line.partition(" ")
        out = re.fullmatch(r'output\s*=\s*"(.*)"', line)
        if not line or line.startswith("#"):
            pass
        elif out:
            print(fill(out[1]))
        elif word in ("command", "if", "repeat", "while"):
            if not rest.endswith("("):
                raise ValueError("open it with ( : " + line)
            head = rest[:-1].strip()
            end = block_end(lines, i)
            body = lines[i + 1:end]
            if word == "command":
                if not any(l and not l.startswith("#") for l in body):
                    raise ValueError("command '" + head + "' needs something to do")
                commands[head] = body
            elif word == "repeat":
                for _ in range(int(value(head))): run(body)
            elif word == "while":
                while value(head): run(body)
            elif value(head):
                run(body)
            i = end
        elif word == "say":
            print(fill(rest))
        elif line in commands:
            run(commands[line])
        elif word in EXTRA:
            extra(word, rest)
        elif word == "ask":
            name, _, question = rest.partition(" ")
            answer = input(fill(question) + " ")
            try: variables[name] = float(answer) if "." in answer else int(answer)
            except ValueError: variables[name] = answer
        elif word == "set":
            name, _, expr = rest.partition("=")
            variables[name.strip()] = value(expr)
        else:
            raise ValueError("unknown command: " + line)
        i += 1

HELP = """HOW TO CODE IN MAKINSO (mak)

output = "Hi!"        show text
say Hi!               also shows text
ask name Your name?   ask a question
set x = 5 * 2         do math
say x is {x}          show a value

command greet (       make your own command
  output = "Hello!"
)
greet                 use it

repeat 3 (            do something 3 times
  say again
)

if x > 3 (            only if true
  say big
)

MORE:
random n 1 10 | choose x a,b,c | add n 1 | wait 2
clear | beep | color green | today d
upper x | lower x | length n x
create a.txt | write a.txt Hi | read x a.txt | list
window 400 300 | circle 50 50 20 red
box 10 10 80 40 blue | text 100 100 Hi | show
player 20 40 20 blue | coin 200 150 yellow  (arrow keys)
enemy 350 250 red | win 5 | background black
line 0 0 100 100 red | gameover

FUNCTIONS (use with set):
""" + ", ".join(FUNCS) + """

Each ) goes on its own line. Click Export to save."""

def check(lines):
    known, stack = set(), []
    for n, line in enumerate(lines, 1):
        word, _, rest = line.partition(" ")
        try:
            if not line or line.startswith("#") or word == "say" or re.fullmatch(r'output\s*=\s*".*"', line) or line in known:
                pass
            elif line == ")":
                kind, filled = stack.pop()
                if kind == "command" and not filled:
                    raise ValueError("a command needs something to do")
                continue
            elif word in ("command", "if", "repeat", "while") and rest.endswith("("):
                head = rest[:-1].strip()
                if word == "command": known.add(head)
                else: ast.parse(head, mode="eval")
                if stack: stack[-1][1] = True
                stack.append([word, False])
                continue
            elif word in EXTRA and len(rest.split()) >= EXTRA[word]:
                pass
            elif word == "set" and "=" in rest:
                ast.parse(rest.split("=", 1)[1].strip(), mode="eval")
            elif word != "ask" or not rest:
                raise ValueError("unknown command: " + line)
            if line and not line.startswith("#") and stack: stack[-1][1] = True
        except IndexError:
            raise ValueError("line %d: extra )" % n)
        except (ValueError, SyntaxError) as e:
            raise ValueError("line %d: %s" % (n, e))
    if stack: raise ValueError("missing )")

def open_file(path):
    print("Reading file...")
    try:
        with open(path, encoding="utf-8-sig") as f:
            lines = [l.strip() for l in f]
        check(lines)
    except Exception as e:
        print("The file can't be read:", e)
        input("Press Enter to close...")
        return
    print("The file can be read!")
    print("Type execute to run it, or stop to close.")
    while True:
        choice = input("mak> ").strip().lower()
        if choice == "stop": break
        if choice == "execute":
            variables.clear(); commands.clear()
            try: run(lines)
            except Exception as e: print("Error:", e)
        else:
            print("Type execute or stop.")

def setup_windows():
    import winreg
    python = sys.executable.replace("pythonw.exe", "python.exe")
    me = os.path.abspath(__file__)
    command = '"%s" "%s" "%%1"' % (python, me)
    classes = "Software\\Classes\\"
    winreg.SetValue(winreg.HKEY_CURRENT_USER, classes + "MakLang\\shell\\open\\command", winreg.REG_SZ, command)
    winreg.SetValue(winreg.HKEY_CURRENT_USER, classes + ".mak", winreg.REG_SZ, "MakLang")
    # backup for "Open with"
    with open(os.path.join(os.path.dirname(me), "mak.bat"), "w", encoding="mbcs") as f:
        f.write('@echo off\n"%s" "%s" "%%~1"\n' % (python, me))

def editor():
    import tkinter as tk
    from tkinter import filedialog, messagebox
    root = tk.Tk()
    root.title("Makinso 6 (mak)")
    box = tk.Text(root, font=("Consolas", 12), undo=True)
    def export():
        path = filedialog.asksaveasfilename(defaultextension=".mak", filetypes=[("Mak file", "*.mak")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(box.get("1.0", "end-1c"))
            messagebox.showinfo("Export", "Saved! Now open your .mak file.")
    def upload():
        path = filedialog.askopenfilename(filetypes=[("Mak file", "*.mak")])
        if path:
            try:
                with open(path, encoding="utf-8-sig") as f: code = f.read()
            except (OSError, UnicodeError) as e:
                messagebox.showerror("Upload", str(e))
                return
            box.delete("1.0", "end")
            box.insert("1.0", code)
    def auto_open():
        try:
            setup_windows()
            messagebox.showinfo("Setup", "Done! Now double-click a .mak file.")
        except Exception as e:
            messagebox.showerror("Setup", str(e))
    def enter(event):
        if box.get("insert linestart", "insert lineend").strip().lower() == "help":
            box.delete("insert linestart", "insert lineend")
            messagebox.showinfo("Help", HELP)
            return "break"
    tk.Label(root, text="Type help and press Enter to learn").pack()
    tk.Button(root, text="Export", command=export).pack()
    tk.Button(root, text="Upload", command=upload).pack()
    tk.Button(root, text="Open .mak automatically", command=auto_open).pack()
    box.pack(fill="both", expand=True)
    box.bind("<Return>", enter)
    box.focus()
    root.mainloop()

if __name__ == "__main__":
    if len(sys.argv) > 1: open_file(sys.argv[1])
    else: editor()
