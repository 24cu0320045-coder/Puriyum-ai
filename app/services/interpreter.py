"""Safe mini Python interpreter + Error Doctor + live line feedback.

Security (mukkiyam): learner code-a exec() panna koodadhu. AST padichu,
allow panna operations mattum run pannum: print, variable, calculation,
input (simulated), if/else, for/while (limit oda), function, list.
import / file / network / os — ellaame block. Step limit + output limit irukku,
so infinite loop server-a hang panna mudiyaadhu.
"""
import ast
import math
import operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
       ast.Mod: operator.mod, ast.USub: operator.neg, ast.Not: operator.not_}
COMPARE = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
           ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
           ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b}
# Safe module: only math, only these functions/constants. No os/sys/file/network.
MATH_FUNCS = {"sqrt": math.sqrt, "ceil": math.ceil, "floor": math.floor,
              "pow": math.pow, "fabs": math.fabs}
MATH_CONSTS = {"pi": math.pi, "e": math.e}
MAX_STEPS = 5000
MAX_OUTPUT_LINES = 100
MAX_CODE_CHARS = 5000


class LearnerError(Exception):
    def __init__(self, error_type: str, message_tanglish: str, line: int | None = None):
        self.error_type = error_type
        self.message_tanglish = message_tanglish
        self.line = line
        super().__init__(message_tanglish)


class _Break(Exception):
    pass


class _Continue(Exception):
    pass


class _Return(Exception):
    def __init__(self, value):
        self.value = value


class _Interpreter:
    def __init__(self, inputs, trace=None):
        self.trace = trace
        self.inputs = list(inputs or [])
        self.out: list[str] = []
        self.steps = 0
        self.functions: dict = {}

    def tick(self, node=None):
        self.steps += 1
        if self.steps > MAX_STEPS:
            raise LearnerError("loop_limit",
                               "Loop romba neram odudhu — nirutha mudiyala pola. "
                               "Loop condition check pannunga (e.g. count increase aagudha?).",
                               getattr(node, "lineno", None))

    # ---------- expressions ----------
    def eval(self, node, env):
        self.tick(node)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float, str, bool)) or node.value is None:
                return node.value
            raise LearnerError("unsupported", "Indha value ippo support illa.", node.lineno)
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            if node.id in ("Print", "PRINT"):
                raise LearnerError("capitalisation",
                                   "Python la print small 'p' dhaan. 'Print' capital la ezhudhina puriyaadhu.",
                                   node.lineno)
            raise LearnerError("name_error",
                               f"'{node.id}' nu oru variable create pannave illa. Spelling check "
                               f"pannunga, illa first {node.id} = ... nu create pannunga.", node.lineno)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = self.eval(node.left, env), self.eval(node.right, env)
            if isinstance(node.op, ast.Mult) and isinstance(left, (str, list)) \
                    and isinstance(right, int) and right > 1000:
                raise LearnerError("too_big", "Romba periya output varum, konjam kammi pannunga.", node.lineno)
            try:
                return OPS[type(node.op)](left, right)
            except TypeError:
                raise LearnerError("type_error",
                                   "Text-um number-um serthu calculation panna mudiyaadhu. "
                                   "Number ku quotes podaadinga: \"20\" text, 20 number.", node.lineno)
            except ZeroDivisionError:
                raise LearnerError("zero_division", "0 vachu divide panna mudiyaadhu.", node.lineno)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](self.eval(node.operand, env))
        if isinstance(node, ast.BoolOp):
            values = [self.eval(v, env) for v in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        if isinstance(node, ast.Compare):
            left = self.eval(node.left, env)
            for op, comp in zip(node.ops, node.comparators):
                right = self.eval(comp, env)
                if type(op) not in COMPARE or not COMPARE[type(op)](left, right):
                    return False
                left = right
            return True
        if isinstance(node, (ast.List, ast.Tuple)):
            return [self.eval(e, env) for e in node.elts]
        if isinstance(node, ast.Dict):
            return {self.eval(k, env): self.eval(v, env)
                    for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.Attribute):
            obj = self.eval(node.value, env)
            if isinstance(obj, dict) and obj.get("__module__") == "math":
                if node.attr in MATH_CONSTS:
                    return MATH_CONSTS[node.attr]
                raise LearnerError("attribute_error",
                                   f"math.{node.attr} ippo support illa. sqrt/ceil/floor/pi use pannunga.", node.lineno)
            if isinstance(obj, dict) and node.attr in obj:
                return obj[node.attr]
            raise LearnerError("attribute_error",
                               f"'{node.attr}' andha object la illa. Peru check pannunga.", node.lineno)
        if isinstance(node, ast.Subscript):
            seq = self.eval(node.value, env)
            if isinstance(node.slice, ast.Slice):
                lo = self.eval(node.slice.lower, env) if node.slice.lower else None
                hi = self.eval(node.slice.upper, env) if node.slice.upper else None
                try:
                    return seq[lo:hi]
                except TypeError:
                    raise LearnerError("index_error", "Slice list/text ku dhaan: items[0:2].", node.lineno)
            idx = self.eval(node.slice, env)
            try:
                return seq[idx]
            except (IndexError, KeyError, TypeError):
                raise LearnerError("index_error",
                                   "List la andha position illa. Counting 0 la irundhu start aagum: "
                                   "first item index 0.", node.lineno)
        if isinstance(node, ast.JoinedStr):  # f-string
            parts = []
            for v in node.values:
                if isinstance(v, ast.Constant):
                    parts.append(str(v.value))
                elif isinstance(v, ast.FormattedValue):
                    parts.append(str(self.eval(v.value, env)))
            return "".join(parts)
        if isinstance(node, ast.Call):
            return self.call(node, env)
        raise LearnerError("unsupported",
                           "Indha code ippo practice lessons la run panna mudiyaadhu. "
                           "Lesson la solli kudutha style la ezhudhi paarunga.",
                           getattr(node, "lineno", None))

    def call(self, node, env):
        if isinstance(node.func, ast.Attribute):  # list.append / text.upper maadhiri safe methods
            obj = self.eval(node.func.value, env)
            method = node.func.attr
            args = [self.eval(a, env) for a in node.args]
            if isinstance(obj, list) and method == "append" and len(args) == 1:
                obj.append(args[0])
                return None
            if isinstance(obj, list) and method == "pop" and not args:
                if not obj:
                    raise LearnerError("index_error", "List empty — pop panna onnum illa.", node.lineno)
                return obj.pop()
            if isinstance(obj, str) and method in ("upper", "lower", "strip", "title") and not args:
                return getattr(obj, method)()
            if isinstance(obj, dict) and obj.get("__module__") == "math":
                if method in MATH_FUNCS:
                    try:
                        return MATH_FUNCS[method](*args)
                    except (ValueError, TypeError):
                        raise LearnerError("type_error", f"math.{method}() ku correct number podunga.", node.lineno)
                raise LearnerError("unsupported", f"math.{method} ippo support illa.", node.lineno)
            if isinstance(obj, list) and method == "sort" and not args:
                try:
                    obj.sort()
                except TypeError:
                    raise LearnerError("type_error", "Sort panna ellaame ore type irukkanum.", node.lineno)
                return None
            if isinstance(obj, list) and method == "reverse" and not args:
                obj.reverse(); return None
            if isinstance(obj, list) and method in ("index", "count") and len(args) == 1:
                try:
                    return getattr(obj, method)(args[0])
                except ValueError:
                    raise LearnerError("index_error", "Andha item list la illa.", node.lineno)
            if isinstance(obj, list) and method == "insert" and len(args) == 2:
                obj.insert(args[0], args[1]); return None
            if isinstance(obj, list) and method == "remove" and len(args) == 1:
                try:
                    obj.remove(args[0])
                except ValueError:
                    raise LearnerError("index_error", "Andha item list la illa.", node.lineno)
                return None
            if isinstance(obj, str) and method == "split":
                return obj.split(args[0]) if args else obj.split()
            if isinstance(obj, str) and method == "join" and len(args) == 1:
                try:
                    return obj.join(str(x) for x in args[0])
                except TypeError:
                    raise LearnerError("type_error", "join ku list podanum: ', '.join(items).", node.lineno)
            if isinstance(obj, str) and method == "replace" and len(args) == 2:
                return obj.replace(str(args[0]), str(args[1]))
            if isinstance(obj, str) and method in ("find", "startswith", "endswith") and len(args) == 1:
                return getattr(obj, method)(str(args[0]))
            if isinstance(obj, dict) and method in ("keys", "values", "items") and not args:
                return list(getattr(obj, method)())
            if isinstance(obj, dict) and method == "get" and args:
                return obj.get(args[0], args[1] if len(args) > 1 else None)
            if isinstance(obj, dict) and "__class__" in obj:
                cls = self.functions.get("__class__:" + obj["__class__"], {})
                if method in cls:
                    params, body = cls[method]
                    local = dict(env); local.update(zip(params, [obj] + args))
                    try:
                        self.exec_block(body, local)
                    except _Return as ret:
                        return ret.value
                    return None
            raise LearnerError("unsupported", f"'{method}' ippo support illa.", node.lineno)
        if not isinstance(node.func, ast.Name):
            raise LearnerError("unsupported", "Indha call ippo support illa.", node.lineno)
        name = node.func.id
        args = [self.eval(a, env) for a in node.args]
        if isinstance(env.get(name), dict) and "__math_func__" in env[name]:
            try:
                return MATH_FUNCS[env[name]["__math_func__"]](*args)
            except (ValueError, TypeError):
                raise LearnerError("type_error", f"{name}() ku correct number podunga.", node.lineno)
        if name == "print":
            if len(self.out) >= MAX_OUTPUT_LINES:
                raise LearnerError("output_limit", "Output romba adhigam, loop check pannunga.", node.lineno)
            self.out.append(" ".join(str(a) for a in args))
            return None
        if name == "input":
            return self.inputs.pop(0) if self.inputs else ""
        if name in ("sorted", "sum", "min", "max", "abs", "round", "bool", "list", "tuple"):
            try:
                fn = {"sorted": sorted, "sum": sum, "min": min, "max": max,
                      "abs": abs, "round": round, "bool": bool, "list": list, "tuple": tuple}[name]
                return fn(*args)
            except (ValueError, TypeError):
                raise LearnerError("type_error",
                                   f"{name}() ku kudutha value correct illa. Example paarunga.", node.lineno)
        if name in ("int", "float", "str", "len"):
            try:
                return {"int": int, "float": float, "str": str, "len": len}[name](args[0])
            except (ValueError, TypeError, IndexError):
                raise LearnerError("type_error",
                                   f"{name}() ku kudutha value correct illa. Example paarunga.", node.lineno)
        if name == "range":
            try:
                r = range(*[int(a) for a in args])
            except (TypeError, ValueError):
                raise LearnerError("type_error", "range() kulla number podanum: range(5).", node.lineno)
            if len(r) > 1000:
                raise LearnerError("too_big", "range romba perusu, 1000 kulla veinga.", node.lineno)
            return list(r)
        if name in ("Print", "PRINT"):
            raise LearnerError("capitalisation",
                               "Python la print small 'p' dhaan. 'Print' capital la ezhudhina puriyaadhu.",
                               node.lineno)
        if ("__class__:" + name) in self.functions:
            obj = {"__class__": name}
            methods = self.functions["__class__:" + name]
            if "__init__" in methods:
                params, body = methods["__init__"]
                local = dict(env); local.update(zip(params, [obj] + args))
                try:
                    self.exec_block(body, local)
                except _Return:
                    pass
            return obj
        if name in self.functions:
            params, body = self.functions[name]
            if len(args) != len(params):
                raise LearnerError("argument_error",
                                   f"{name}() ku {len(params)} value venum, neenga {len(args)} kuduthirukeenga.",
                                   node.lineno)
            local = dict(env)
            local.update(zip(params, args))
            try:
                self.exec_block(body, local)
            except _Return as ret:
                return ret.value
            return None
        raise LearnerError("unsupported",
                           f"'{name}' innum lesson la varala, illa function create pannala. "
                           "print/input/len/range mattum ready-made.", node.lineno)

    # ---------- statements ----------
    def exec_block(self, stmts, env):
        for stmt in stmts:
            self.exec_stmt(stmt, env)

    def exec_stmt(self, stmt, env):
        self.tick(stmt)
        if self.trace is not None and len(self.trace) < 100:
            self.trace.append({"line": getattr(stmt, "lineno", 0),
                               "variables": {k: repr(v)[:60] for k, v in env.items()
                                             if not k.startswith("__")},
                               "output_so_far": "\n".join(self.out)})
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target = stmt.targets[0]
            value = self.eval(stmt.value, env)
            if isinstance(target, ast.Name):
                env[target.id] = value
                return
            if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name):
                obj = env.get(target.value.id)
                if isinstance(obj, dict):
                    obj[target.attr] = value
                    return
            if isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name):
                seq = env.get(target.value.id)
                idx = self.eval(target.slice, env)
                try:
                    seq[idx] = value
                    return
                except Exception:
                    raise LearnerError("index_error", "List la andha position illa.", stmt.lineno)
        elif isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name) \
                and type(stmt.op) in OPS:
            if stmt.target.id not in env:
                raise LearnerError("name_error",
                                   f"'{stmt.target.id}' first create pannunga, aprom += use pannalam.",
                                   stmt.lineno)
            env[stmt.target.id] = OPS[type(stmt.op)](env[stmt.target.id],
                                                      self.eval(stmt.value, env))
            return
        elif isinstance(stmt, ast.Expr):
            self.eval(stmt.value, env)
            return
        elif isinstance(stmt, ast.If):
            branch = stmt.body if self.eval(stmt.test, env) else stmt.orelse
            self.exec_block(branch, env)
            return
        elif isinstance(stmt, ast.For) and isinstance(stmt.target, ast.Name):
            for item in self.eval(stmt.iter, env):
                self.tick(stmt)
                env[stmt.target.id] = item
                try:
                    self.exec_block(stmt.body, env)
                except _Break:
                    break
                except _Continue:
                    continue
            return
        elif isinstance(stmt, ast.While):
            while self.eval(stmt.test, env):
                self.tick(stmt)
                try:
                    self.exec_block(stmt.body, env)
                except _Break:
                    break
                except _Continue:
                    continue
            return
        elif isinstance(stmt, ast.Try):
            try:
                self.exec_block(stmt.body, env)
            except LearnerError:
                if stmt.handlers:
                    self.exec_block(stmt.handlers[0].body, env)
                else:
                    raise
            return
        elif isinstance(stmt, ast.ClassDef):
            methods = {}
            for item in stmt.body:
                if isinstance(item, ast.FunctionDef):
                    methods[item.name] = ([a.arg for a in item.args.args], item.body)
            self.functions["__class__:" + stmt.name] = methods
            return
        elif isinstance(stmt, ast.Break):
            raise _Break()
        elif isinstance(stmt, ast.Continue):
            raise _Continue()
        elif isinstance(stmt, ast.Pass):
            return
        elif isinstance(stmt, ast.FunctionDef):
            self.functions[stmt.name] = ([a.arg for a in stmt.args.args], stmt.body)
            return
        elif isinstance(stmt, ast.Return):
            raise _Return(self.eval(stmt.value, env) if stmt.value else None)
        elif isinstance(stmt, ast.Import):
            for alias in stmt.names:
                if alias.name == "math":
                    env[alias.asname or "math"] = {"__module__": "math"}
                else:
                    raise LearnerError("blocked_import",
                                       f"'{alias.name}' import allowed illa — practice la math mattum safe. "
                                       "Server safe-aa irukkanum nu dhaan.", stmt.lineno)
            return
        elif isinstance(stmt, ast.ImportFrom):
            if stmt.module == "math":
                for alias in stmt.names:
                    if alias.name in MATH_FUNCS:
                        env[alias.asname or alias.name] = {"__math_func__": alias.name}
                    elif alias.name in MATH_CONSTS:
                        env[alias.asname or alias.name] = MATH_CONSTS[alias.name]
                    else:
                        raise LearnerError("blocked_import", f"math.{alias.name} ippo support illa.", stmt.lineno)
                return
            raise LearnerError("blocked_import",
                               "Indha import allowed illa — practice la math mattum safe.", stmt.lineno)
        raise LearnerError("unsupported",
                           "Indha line ippo lessons la varala. print, variable, if, loop, "
                           "function, list — idhu dhaan ippo practice.", stmt.lineno)


def _syntax_message(e: SyntaxError) -> tuple[str, str]:
    msg = "Code ezhudhuradhu la chinna thappu (syntax error). "
    text = str(e)
    if "unterminated string" in text or "EOL" in text:
        return "missing_quotes", msg + "Quotes close pannala pola — print(\"...\") rendu quotes-um irukka paarunga."
    if "expected ':'" in text:
        return "missing_colon", msg + "if/for/def line kadaisila ':' (colon) podanum."
    if "indent" in text.lower():
        return "indentation", msg + "Ulla lines ku 4 space vidanum (indentation). Ellaa ulla line-um ore alavu space."
    return "syntax_error", msg + f"Line {e.lineno} check pannunga: bracket/quotes correct-aa irukka?"


def run_code(code: str, simulated_input: list[str] | None = None) -> dict:
    """Return {ok, output, error_type, error_tanglish, error_line}."""
    if len(code) > MAX_CODE_CHARS:
        return {"ok": False, "output": "", "error_type": "too_big",
                "error_tanglish": "Code romba perusu. Chinna code la try pannunga.", "error_line": None}
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        error_type, message = _syntax_message(e)
        return {"ok": False, "output": "", "error_type": error_type,
                "error_tanglish": message, "error_line": e.lineno}
    interp = _Interpreter(simulated_input)
    try:
        interp.exec_block(tree.body, {})
    except LearnerError as e:
        return {"ok": False, "output": "\n".join(interp.out), "error_type": e.error_type,
                "error_tanglish": e.message_tanglish, "error_line": e.line}
    except (_Break, _Continue):
        return {"ok": False, "output": "\n".join(interp.out), "error_type": "break_outside",
                "error_tanglish": "break/continue loop kulla dhaan use pannanum.", "error_line": None}
    except _Return:
        return {"ok": False, "output": "\n".join(interp.out), "error_type": "return_outside",
                "error_tanglish": "return function kulla dhaan use pannanum.", "error_line": None}
    except RecursionError:
        return {"ok": False, "output": "\n".join(interp.out), "error_type": "recursion",
                "error_tanglish": "Function thannaiye kooptute irukku (recursion). Niruthura condition podunga.",
                "error_line": None}
    return {"ok": True, "output": "\n".join(interp.out), "error_type": "",
            "error_tanglish": "", "error_line": None}


def line_feedback(code: str) -> dict:
    """Live editor feedback: ovvoru line-um green (ok) / red (thappu) + Tanglish hint."""
    lines = code.split("\n")
    feedback = [{"line": i + 1, "status": "ok" if line.strip() else "empty", "hint_tanglish": ""}
                for i, line in enumerate(lines)]
    try:
        ast.parse(code)
    except SyntaxError as e:
        error_type, message = _syntax_message(e)
        if e.lineno and 1 <= e.lineno <= len(feedback):
            feedback[e.lineno - 1] = {"line": e.lineno, "status": "error",
                                      "hint_tanglish": message}
        return {"syntax_ok": False, "lines": feedback,
                "summary_tanglish": message}
    # Syntax ok — common learner mistakes check (run pannaama static check)
    defined: set[str] = set()
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    defined.add(t.id)
        if isinstance(node, ast.FunctionDef):
            defined.add(node.name)
            defined.update(a.arg for a in node.args.args)
        if isinstance(node, ast.For) and isinstance(node.target, ast.Name):
            defined.add(node.target.id)
    builtins = {"print", "input", "int", "float", "str", "len", "range", "True", "False", "None", "sorted", "sum", "min", "max", "abs", "round", "bool", "list", "tuple", "math", "sqrt", "ceil", "floor"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in ("Print", "PRINT"):
                feedback[node.lineno - 1] = {
                    "line": node.lineno, "status": "error",
                    "hint_tanglish": "print small 'p' dhaan — 'Print' capital thappu."}
            elif node.id not in defined and node.id not in builtins:
                feedback[node.lineno - 1] = {
                    "line": node.lineno, "status": "warning",
                    "hint_tanglish": f"'{node.id}' create pannala pola — spelling check pannunga."}
        if isinstance(node, ast.Import) and any(a.name != "math" for a in node.names):
            feedback[node.lineno - 1] = {
                "line": node.lineno, "status": "error",
                "hint_tanglish": "Practice la import math mattum safe — vera import allowed illa."}
        if isinstance(node, ast.ImportFrom) and node.module != "math":
            feedback[node.lineno - 1] = {
                "line": node.lineno, "status": "error",
                "hint_tanglish": "Practice la from math import mattum safe."}
    has_error = any(f["status"] == "error" for f in feedback)
    return {"syntax_ok": not has_error, "lines": feedback,
            "summary_tanglish": ("Oru line la thappu irukku, red line paarunga." if has_error
                                 else "Code structure correct! Run panni paarunga.")}


def trace_code(code: str, simulated_input: list[str] | None = None) -> dict:
    """Visual execution: ovvoru step line + variables + output (real interpreter trace)."""
    if len(code) > MAX_CODE_CHARS:
        return {"ok": False, "steps": [], "output": "", "error_tanglish": "Code romba perusu."}
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        _, message = _syntax_message(e)
        return {"ok": False, "steps": [], "output": "", "error_tanglish": message}
    steps: list[dict] = []
    interp = _Interpreter(simulated_input, trace=steps)
    try:
        interp.exec_block(tree.body, {})
        return {"ok": True, "steps": steps, "output": "\n".join(interp.out), "error_tanglish": ""}
    except LearnerError as e:
        return {"ok": False, "steps": steps, "output": "\n".join(interp.out),
                "error_tanglish": e.message_tanglish, "error_line": e.line}
    except (_Return, RecursionError):
        return {"ok": False, "steps": steps, "output": "\n".join(interp.out),
                "error_tanglish": "Code niruthiten — return/recursion check pannunga."}
