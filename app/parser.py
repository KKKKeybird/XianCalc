"""A deliberately small mathematical language. No user text is executed."""

import re


class InputError(ValueError):
    pass


UNARY = set(
    """sin cos tan asin acos atan arcsin arccos arctan sinh cosh tanh
cot sec csc ln log exp abs sqrt floor ceil det inv rank trace transpose
factor expand simplify factorial re im arg conjugate sign erf erfc zeta Gamma betaFn besselj bessely sinc acosh asinh atanh sind cosd tand""".split()
)
COMMANDS = UNARY | set(
    """diff int sum prod limit lim solve series gcd lcm binomial mean median variance stdev
    grad gradient jacobian hessian divergence curl laplacian partial
    eigenvalues eigenvectors charpoly nullspace rref dot cross norm distance angle adjugate
    linsolve nsolve nint leftlim rightlim domain range minimize maximize critical
    apart cancel together trigsimp expandtrig discriminant resultant
    laplace invlaplace normalpdf normalcdf binompdf binomcdf poissonpdf poissoncdf
    samplevar samplestdev covariance correlation permutations modulus
    """.split()
)
GREEK = set(
    "alpha beta gamma delta epsilon theta lambda mu nu xi rho sigma tau phi psi omega".split()
)
ALIASES = {
    "coloneq": ":=",
    "coloneqq": ":=",
    "cdot": "*",
    "times": "*",
    "div": "/",
    "colon": ":",
    "to": "->",
    "rightarrow": "->",
    "infty": "oo",
    "infinity": "oo",
    "dfrac": "frac",
    "tfrac": "frac",
    "prime": "'",
    "lvert": "|",
    "rvert": "|",
    "vert": "|",
    "partial": "d",
    "lg": "log",
    "lbrace": "{",
    "rbrace": "}",
    "lbrack": "[",
    "rbrack": "]",
    "exponentialE": "e",
    "imaginaryI": "i",
    "differentialD": "d",
    "arcsin": "asin",
    "arccos": "acos",
    "arctan": "atan",
    "le": "<=",
    "ge": ">=",
    "leq": "<=",
    "geq": ">=",
    "neq": "!=",
    "ne": "!=",
}
SYMBOLS = {"pi", "oo"} | GREEK
WORDS = COMMANDS | SYMBOLS
CLOSE = {"(": ")", "[": "]", "{": "}"}
NUMBER = re.compile(r"(?:\d+(?:\.\d*)?|\.\d+)")
WORD = "|".join(sorted(WORDS | {"infty"}, key=len, reverse=True))
TOKEN = re.compile(
    r"\\[a-zA-Z]+|->|:=|<=|>=|!=|<|>|"
    + NUMBER.pattern
    + "|"
    + WORD
    + r"|[a-zA-Z]|[{}()[\]+*/^_=,;:!|'\-]"
)
TRANS = str.maketrans(
    {
        "°": "*pi/180",
        "×": "*",
        "≤": "<=",
        "≥": ">=",
        "≠": "!=",
        "·": "*",
        "÷": "/",
        "−": "-",
        "π": "pi",
        "∞": "oo",
        "∑": "sum",
        "√": r"\sqrt ",
        "²": "^2",
        "³": "^3",
        "′": "'",
        "→": "->",
        "\u200b": "",
    }
)


def tokens(text):
    if not isinstance(text, str) or len(text) > 1024:
        raise InputError("单行最多 1024 个字符")
    text = text.strip().strip("$").translate(TRANS)
    text = re.sub(r"(?<![a-zA-Z])sum_\(([a-zA-Z]=[^()]*)\)", r"sum_{\1}", text)
    if text.startswith((r"\(", r"\[")) and text.endswith((r"\)", r"\]")):
        text = text[2:-2]
    text = re.sub(r"\\(?:bigg?|Bigg?)[lr]?(?=[(\[)\]])", "", text)
    text = re.sub(r"\\(?:left|right|displaystyle|limits|nolimits|mleft|mright)\b", "", text)
    text = re.sub(r"\\operatorname\s*\{\\mathrm\{([A-Za-z]+)\}\}", r"\\operatorname{\1}", text)
    for command in re.findall(r"\\operatorname\s*\{([A-Za-z]+)\}", text):
        if command not in COMMANDS:
            raise InputError(f"暂不支持函数 {command}")
    text = re.sub(r"\\(?:operatorname|mathrm|mathit|text|mathbf)\s*\{([A-Za-z]+)\}", r" \1 ", text)
    text = re.sub(r"\\(?:,|;|:|!| |quad\b|qquad\b|thinspace\b)", " ", text)
    text = re.sub(
        r"\\lim_\{([a-zA-Z])\\to\s*([+-]?[0-9.]+)\^\{?([+-])\}?\}\s*(.+)$",
        lambda m: ("rightlim" if m[3] == "+" else "leftlim") + f"({m[4]},{m[1]},{m[2]})",
        text,
    )
    text = text.replace(r"\begin{cases}", "").replace(r"\end{cases}", "").replace("&=", "=")
    text = re.sub(r"\\begin\{[bp]?matrix\}", " [", text)
    text = re.sub(r"\\end\{[bp]?matrix\}", "] ", text).replace("\\\\", ";").replace("&", ",")
    text = re.sub(r"\^\{((?:\s*\\prime\s*)+)\}", lambda m: "'" * m[1].count(r"\prime"), text)
    text = text.replace(r"^\prime", "'")
    # MathLive can omit the braces around two single-atom arguments.
    text = re.sub(r"\\(?:d|t)?frac\s*(\d)\s*(\d)", r"\\frac{\1}{\2}", text)

    text = text.replace(r"\%", "/100").replace("%", "/100")
    if r"\placeholder" in text:
        raise InputError("请填完公式中的空格")
    result = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = TOKEN.match(text, pos)
        if not m:
            raise InputError(f"暂不支持符号 {text[pos]}")
        tok = m.group()
        pos = m.end()
        if tok.startswith("\\"):
            name = tok[1:]
            if name not in WORDS | {"frac"} and name not in ALIASES:
                raise InputError(f"暂不支持命令 {tok}")
            tok = ALIASES.get(name, name)
        if tok == "=" and result and result[-1] == ":":
            result[-1] = ":="
        else:
            result.append(tok)
    if len(result) > 320:
        raise InputError("请将长公式拆成多行")
    return result


def is_letter(t):
    return t in GREEK or (len(t) == 1 and t.isascii() and t.isalpha())


def is_variable(t):
    return is_letter(t) and t not in ("i", "e")


def split_relation(ts):
    depth = 0
    split = None
    for i, t in enumerate(ts):
        if t in CLOSE:
            depth += 1
        elif t in CLOSE.values():
            depth -= 1
        elif t in ("=", ":=", "<", ">", "<=", ">=", "!=") and depth == 0:
            if split is not None:
                raise InputError("请将多个关系式分行输入")
            split = i
        if depth < 0:
            raise InputError("请检查括号")
    if depth:
        raise InputError("请补全括号")
    if split is None:
        return [], "", ts
    if not split or split == len(ts) - 1:
        raise InputError("请补全关系式")
    return ts[:split], ts[split], ts[split + 1 :]


class Parser:
    """Pratt parser. Tuples are immutable and independent of SymPy."""

    def __init__(self, ts, functions=()):
        self.ts = ts
        self.index = 0
        self.functions = functions

    def peek(self, delta=0):
        k = self.index + delta
        return self.ts[k] if k < len(self.ts) else ""

    def pop(self, expected=None):
        t = self.peek()
        if not t or (expected and t != expected):
            raise InputError(f"缺少 {expected}" if expected else "请补全表达式")
        self.index += 1
        return t

    def eat(self, t):
        if self.peek() == t:
            self.index += 1
            return True
        return False

    def parse(self):
        tree = self.expr()
        if self.peek():
            raise InputError(f"请检查 {self.peek()} 附近的写法")
        return tree

    def group(self):
        opening = self.pop()
        if opening not in CLOSE:
            raise InputError("请使用括号")
        body = self.expr()
        self.pop(CLOSE[opening])
        return body

    def arg(self):
        if self.peek() in CLOSE:
            return self.group()
        return self.atom(self.pop())

    def arguments(self):
        self.pop("(")
        items = [self.expr()]
        while self.eat(","):
            items.append(self.expr())
        self.pop(")")
        return items

    def expr(self, bp=0, *, differential=False):
        t = self.pop()
        if t in ("+", "-"):
            left = self.expr(25)
            if t == "-":
                left = ("neg", left)
        else:
            left = self.atom(t)
        while op := self.peek():
            if differential and op == "d" and is_variable(self.peek(1)):
                break
            if op == "!":
                self.pop()
                left = ("factorial", left)
                continue
            if op in ("+", "-"):
                prec = 10
            elif op in ("*", "/"):
                prec = 20
            elif op == "^":
                prec = 30
            elif (
                op in CLOSE or is_letter(op) or op in WORDS or op == "frac" or NUMBER.fullmatch(op)
            ):
                prec = 20
                op = "implicit"
            else:
                break
            if prec <= bp:
                break
            if op == "implicit":
                if left[0] == "number" and NUMBER.fullmatch(self.peek()):
                    raise InputError("两个数之间需要运算符")
                op = "*"
            else:
                self.pop()
            right = self.expr(prec - (op == "^"), differential=differential)
            left = (op, left, right)
        return left

    def bounds(self):
        lo = hi = None
        for _ in range(2):
            if self.eat("_"):
                lo = self.arg()
            elif self.eat("^"):
                hi = self.arg()
        if (lo is None) != (hi is None):
            raise InputError("请同时给出上下限")
        return [] if lo is None else [lo, hi]

    def atom(self, t):
        if NUMBER.fullmatch(t):
            if len(t) > 100:
                raise InputError("单个数字最多 100 位")
            return ("number", t)
        if t in ("(", "{"):
            self.index -= 1
            return self.group()
        if t == "[":
            rows = [[self.expr()]]
            while self.peek() in (",", ";"):
                if self.pop() == ";":
                    rows.append([])
                rows[-1].append(self.expr())
            self.pop("]")
            if len(rows) == len(rows[0]) == 1:
                return rows[0][0]
            if max(len(rows), len(rows[0])) > 10 or any(len(r) != len(rows[0]) for r in rows):
                raise InputError("矩阵各行需等长，最多 10×10")
            return ("matrix", tuple(tuple(r) for r in rows))
        if t == "|":
            body = self.expr()
            self.pop("|")
            return ("abs", body)
        if t == "frac":
            start = self.index
            # d/dx and d^n/dx^n, including MathLive's grouping braces.
            for n in range(1, min(19, len(self.ts) - start + 1)):
                part = self.ts[start : start + n]
                if part[-1] != "}" or part.count("{") != part.count("}"):
                    continue
                m = re.fullmatch(
                    r"\{d(?:\^\{?(\d+)\}?)?\}\{d([a-zA-Z])(?:\^\{?(\d+)\}?)?\}", "".join(part)
                )
                if m and m[1] == m[3]:
                    self.index += n
                    return ("diff", self.expr(10), ("symbol", m[2]), ("number", m[1] or "1"))
            return ("/", self.arg(), self.arg())
        if t == "sqrt" and self.eat("["):
            order = self.expr()
            self.pop("]")
            return ("root", self.arg(), order)
        if t in ("sum", "prod") and self.peek() in ("_", "^"):
            hi = None
            if self.eat("^"):
                hi = self.arg()
            self.pop("_")
            self.pop("{")
            var = self.pop()
            self.pop("=")
            lo = self.expr()
            self.pop("}")
            if hi is None:
                self.pop("^")
                hi = self.arg()
            return (t, self.expr(10), ("symbol", var), lo, hi)
        if t == "lim" and self.eat("_"):
            self.pop("{")
            var = self.pop()
            self.pop("->")
            target = self.expr()
            self.pop("}")
            return ("limit", self.expr(10), ("symbol", var), target)
        if t == "int" and (self.peek() != "(" or "," not in self.ts[self.index :]):
            bounds = self.bounds()
            if self.peek() == "d" and is_variable(self.peek(1)):
                body = ("number", "1")
            else:
                body = self.expr(differential=True)
            self.pop("d")
            return ("int", body, ("symbol", self.pop()), *bounds)
        if t in UNARY:
            power = base = None
            if self.eat("^"):
                power = self.arg()
            if t == "log" and self.eat("_"):
                base = self.arg()
            if self.peek() == "(":
                args = self.arguments()
            elif self.peek() == "{":
                args = [self.group()]
            else:
                args = [self.expr(19, differential=True)]
            if base:
                args.append(base)
            if power == ("neg", ("number", "1")) and t in {"sin", "cos", "tan"}:
                raise InputError("请用 arcsin、arccos、arctan 或显式分数区分反函数与倒数")
            node = (ALIASES.get(t, t), *args)
            return ("^", node, power) if power else node
        if t in COMMANDS:
            return ("limit" if t == "lim" else t, *self.arguments())
        if is_letter(t) or t in SYMBOLS:
            n = 0
            while self.eat("'"):
                n += 1
            if n or (t in self.functions and self.peek() == "("):
                return ("call", t, n, self.group())
            return ("symbol", t)
        raise InputError(f"请检查 {t} 附近的写法")
