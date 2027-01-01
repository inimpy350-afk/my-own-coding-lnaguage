"""Makinso 8.0 - run: python makinso.py game.mak"""
import ast, html, math, operator, os, random, re, sys, time, webbrowser
from pathlib import Path

V, CMDS, SCENES, LISTS = {}, {}, {}, {}
PAGE = {"html": [], "css": [], "js": []}
FOLDER = Path(".")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
       ast.USub: operator.neg, ast.UAdd: operator.pos}
FUNCS = {n: getattr(math, n) for n in "sqrt pow floor ceil sin cos tan asin acos atan log log10 exp".split()}
FUNCS.update(abs=abs, round=round, min=min, max=max, ceiling=math.ceil, truncate=math.trunc,
             sign=lambda x: (x > 0) - (x < 0))
COLORS = dict(red=91, green=92, yellow=93, blue=94, cyan=96, white=97, gray=90)

class Jump(Exception): pass
class Stop(Exception): pass

def fill(t):
    for k, v in V.items():
        t = t.replace("{%s}" % k, str(v))
    return t

def number(x):
    f = float(x)
    return int(f) if f.is_integer() else f

def calc(expr):
    def ev(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return float(n.value)
        if isinstance(n, ast.Name): return math.pi if n.id == "pi" else float(V[n.id])
        if isinstance(n, ast.BinOp): return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp): return OPS[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Call): return FUNCS[n.func.id](*[ev(a) for a in n.args])
        raise ValueError("bad math: " + expr)
    return number(ev(ast.parse(fill(expr), mode="eval").body))

def test(c):
    m = re.fullmatch(r'(\w+) (==|!=|<=|>=|<|>|has) "?(.*?)"?', c)
    if not m: raise ValueError("bad condition: " + c)
    a, op, b = str(V.get(m[1], "")), m[2], fill(m[3])
    if op == "==": return a.lower() == b.lower()
    if op == "!=": return a.lower() != b.lower()
    if op == "has": return b.lower() in a.lower()
    return {"<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge}[op](float(a), float(b))

def safe(name):
    if not re.fullmatch(r"[\w-]+\.(txt|html)", name):
        raise ValueError("only name.txt or name.html allowed")
    return FOLDER / name

def website(name):
    def put(kind):
        text = "\n".join(PAGE[kind])
        return re.sub(r"\{\{(\w+)\}\}", lambda m: html.escape(str(V.get(m[1], m[0]))), text)
    safe(name).write_text(
        '<!doctype html>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width">\n'
        f"<style>\n{put('css')}\n</style>\n<body>\n{put('html')}\n<script>\n{put('js')}\n</script>\n",
        encoding="utf-8")

def parse(lines, i=0):
    out = []
    while i < len(lines):
        line = lines[i].strip(); i += 1
        if not line or line.startswith("#"): continue
        if line == ")": return out, i
        raw = re.fullmatch(r"(html|css|js) \(", line)
        if raw:
            body = []
            while i < len(lines) and lines[i].strip() != "end " + raw[1]:
                body.append(lines[i]); i += 1
            if i == len(lines): raise ValueError("missing: end " + raw[1])
            i += 1
            out.append(("raw " + raw[1], "\n".join(body)))
        elif line.endswith(" ("):
            body, i = parse(lines, i)
            out.append((line[:-2], body))
        else:
            out.append((line, []))
    return out, i

def run(block):
    last = True
    for head, body in block:
        if head.startswith("raw "): PAGE[head[4:]].append(body); continue
        if head == "else":
            if not last: run(body)
            continue
        m = re.fullmatch(r"(\w+)\((.*)\)", head)
        if head.startswith("output = "): print(fill(head[10:-1])); continue
        if not m: raise ValueError("unknown line: " + head)
        cmd, arg = m[1], m[2]
        a = [x.strip() for x in arg.split(",", 2)]
        text = fill(arg[1:-1]) if arg[:1] == '"' else arg
        # value after the first comma, without quotes
        rest = arg.split(",", 1)[1].strip() if "," in arg else ""
        val = rest[1:-1] if rest[:1] == '"' else rest
        if cmd in ("say", "print"): print(text)
        elif cmd == "ask": V[a[0]] = input(fill(val) + " ").strip()
        elif cmd == "set": V[a[0]] = fill(val)
        elif cmd == "calc": V[a[0]] = calc(rest)
        elif cmd in ("add", "sub", "mul", "div"):
            f = {"add": operator.add, "sub": operator.sub, "mul": operator.mul, "div": operator.truediv}[cmd]
            V[a[0]] = number(f(float(V.get(a[0], 0)), calc(rest)))
        elif cmd == "random": V[a[0]] = random.randint(int(a[1]), int(a[2]))
        elif cmd == "upper": V[arg] = str(V[arg]).upper()
        elif cmd == "lower": V[arg] = str(V[arg]).lower()
        elif cmd == "length": V[arg] = len(str(V[arg]))
        elif cmd == "reverse": V[arg] = str(V[arg])[::-1]
        elif cmd == "replace":
            x = re.fullmatch(r'(\w+), "(.*)", "(.*)"', arg); V[x[1]] = str(V[x[1]]).replace(x[2], x[3])
        elif cmd == "list": LISTS[arg] = []
        elif cmd == "push": LISTS[a[0]].append(fill(val))
        elif cmd == "pick": V[a[0]] = random.choice(LISTS[a[1]])
        elif cmd == "item": V[a[0]] = LISTS[a[1]][int(calc(a[2])) - 1]
        elif cmd == "count": V[a[0]] = len(LISTS[a[1]])
        elif cmd == "sort": LISTS[arg].sort()
        elif cmd == "if":
            last = test(arg)
            if last: run(body)
        elif cmd == "repeat":
            for n in range(int(calc(arg))): V["i"] = n + 1; run(body)
        elif cmd == "while":
            for n in range(100000):
                if not test(arg): break
                run(body)
            else: raise ValueError("endless loop")
        elif cmd == "each":
            for x in list(LISTS[a[1]]): V[a[0]] = x; run(body)
        elif cmd == "clear": os.system("cls" if os.name == "nt" else "clear")
        elif cmd == "wait": time.sleep(float(arg))
        elif cmd == "color": print(f"\033[{COLORS[arg]}m", end="")
        elif cmd == "beep": print("\a", end="")
        elif cmd == "time": V[arg] = time.strftime("%H:%M")
        elif cmd == "date": V[arg] = time.strftime("%d.%m.%Y")
        elif cmd == "save": safe(val).write_text(str(V[a[0]]), encoding="utf-8")
        elif cmd == "load":
            p = safe(val)
            if p.exists(): V[a[0]] = p.read_text(encoding="utf-8").strip()
        elif cmd in ("heading", "text", "button"):
            tag = {"heading": "h1", "text": "p", "button": "button"}[cmd]
            PAGE["html"].append(f"<{tag}>{html.escape(text)}</{tag}>")
        elif cmd == "website": website(text)
        elif cmd == "show": website(text); webbrowser.open(safe(text).resolve().as_uri())
        elif cmd == "goto": raise Jump(arg)
        elif cmd == "stop": raise Stop
        elif cmd in CMDS: run(CMDS[cmd])
        else: raise ValueError("unknown command: " + head)

def main():
    global FOLDER
    if os.name == "nt": os.system("")  # turns on colors
    file = Path(sys.argv[1] if len(sys.argv) > 1 else input("Which .mak file? ").strip('"'))
    try:
        FOLDER = file.resolve().parent
        tree, _ = parse(file.read_text(encoding="utf-8-sig").splitlines())
        start = []
        for head, body in tree:
            if m := re.fullmatch(r"scene\((\w+)\)", head): SCENES[m[1]] = body
            elif m := re.fullmatch(r"command (\w+)", head):
                if not body: raise ValueError(f"command {m[1]} needs something it does")
                CMDS[m[1]] = body
            else: start.append((head, body))
        block = start
        while block is not None:
            try: run(block); block = None
            except Jump as j: block = SCENES[str(j)]
    except Stop: pass
    except Exception as e: print("Mak error:", type(e).__name__, e)

if __name__ == "__main__": main()
