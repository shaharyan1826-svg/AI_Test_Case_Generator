"""
AST Parser & Static Code Analyzer
Extracts functions, parameters, type annotations, default values, raised exceptions,
external function calls (for mock generation), return behavior, and cyclomatic complexity.
"""

import ast


class ASTCodeAnalyzer:
    """Parses Python source code into AST and extracts rich metadata for test generation."""

    def __init__(self):
        self.type_keywords = {
            'int': ['count', 'num', 'index', 'size', 'length', 'age', 'year', 'id', 'qty', 'limit', 'offset', 'a', 'b', 'x', 'y', 'n'],
            'float': ['price', 'amount', 'rate', 'ratio', 'percent', 'discount', 'tax', 'score', 'weight', 'height', 'balance', 'total'],
            'str': ['name', 'text', 'message', 'string', 'title', 'email', 'url', 'path', 'token', 'key', 'code', 'label', 'query'],
            'bool': ['is_', 'has_', 'should_', 'can_', 'flag', 'enabled', 'active', 'valid', 'debug', 'strict'],
            'list': ['items', 'list', 'array', 'values', 'numbers', 'records', 'elements', 'rows', 'tags', 'ids'],
            'dict': ['dict', 'mapping', 'config', 'data', 'payload', 'params', 'headers', 'user', 'profile', 'options']
        }

    def infer_parameter_type(self, param_name, annotation=None, default_val=None):
        if annotation:
            ann_clean = annotation.lower()
            for known in ['int', 'float', 'str', 'bool', 'list', 'dict', 'tuple', 'set']:
                if known in ann_clean:
                    return known
            return annotation

        if default_val is not None:
            if isinstance(default_val, bool):
                return 'bool'
            if isinstance(default_val, int):
                return 'int'
            if isinstance(default_val, float):
                return 'float'
            if isinstance(default_val, str):
                return 'str'
            if isinstance(default_val, list):
                return 'list'
            if isinstance(default_val, dict):
                return 'dict'

        name_lower = param_name.lower()
        for dtype, keywords in self.type_keywords.items():
            if any(kw == name_lower or (len(kw) > 2 and kw in name_lower) for kw in keywords):
                return dtype

        return 'int'

    def _extract_annotation_str(self, annotation_node):
        if annotation_node is None:
            return None
        if isinstance(annotation_node, ast.Name):
            return annotation_node.id
        if isinstance(annotation_node, ast.Constant):
            return str(annotation_node.value)
        if isinstance(annotation_node, ast.Subscript):
            return ast.unparse(annotation_node) if hasattr(ast, 'unparse') else 'Any'
        return None

    def _analyze_function_body(self, func_node):
        raises = set()
        external_calls = set()
        has_return_value = False
        branch_count = 1
        zero_div_guards = []

        builtins_skip = {
            'len', 'max', 'min', 'sum', 'abs', 'round', 'int', 'float',
            'str', 'bool', 'list', 'dict', 'set', 'range', 'enumerate',
            'zip', 'isinstance', 'print'
        }

        for child in ast.walk(func_node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.IfExp)):
                branch_count += 1
            elif isinstance(child, ast.Raise):
                if isinstance(child.exc, ast.Call) and isinstance(child.exc.func, ast.Name):
                    raises.add(child.exc.func.id)
                elif isinstance(child.exc, ast.Name):
                    raises.add(child.exc.id)
                else:
                    raises.add("Exception")
            elif isinstance(child, ast.Return) and child.value is not None:
                has_return_value = True
            elif isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    if child.func.id not in builtins_skip:
                        external_calls.add(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    if isinstance(child.func.value, ast.Name):
                        mod_name = child.func.value.id
                        if mod_name not in {'self', 'cls', 're', 'math', 'json', 'datetime'}:
                            external_calls.add(f"{mod_name}.{child.func.attr}")
            elif isinstance(child, ast.BinOp) and isinstance(child.op, (ast.Div, ast.FloorDiv, ast.Mod)):
                if isinstance(child.right, ast.Name):
                    zero_div_guards.append(child.right.id)

        return {
            "raises": sorted(list(raises)),
            "calls": sorted(list(external_calls)),
            "has_return_value": has_return_value,
            "complexity": branch_count,
            "zero_div_params": sorted(list(set(zero_div_guards)))
        }

    def parse_source(self, source_code):
        tree = ast.parse(source_code)
        functions = []

        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                if node.name.startswith('_'):
                    continue

                args = node.args.args
                defaults = [None] * (len(args) - len(node.args.defaults)) + list(node.args.defaults)
                params = []

                for arg, default_node in zip(args, defaults):
                    if arg.arg in ('self', 'cls'):
                        continue
                    annotation = self._extract_annotation_str(arg.annotation)
                    default_val = None
                    has_default = default_node is not None
                    if isinstance(default_node, ast.Constant):
                        default_val = default_node.value

                    inferred_type = self.infer_parameter_type(arg.arg, annotation, default_val)
                    params.append({
                        "name": arg.arg,
                        "annotation": annotation,
                        "inferred_type": inferred_type,
                        "has_default": has_default,
                        "default_value": repr(default_val) if has_default else None
                    })

                body_info = self._analyze_function_body(node)
                functions.append({
                    "name": node.name,
                    "params": params,
                    "lineno": node.lineno,
                    "end_lineno": getattr(node, 'end_lineno', node.lineno),
                    "docstring": ast.get_docstring(node),
                    "return_annotation": self._extract_annotation_str(node.returns),
                    **body_info
                })

        return functions
