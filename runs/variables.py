import json
import re


VAR_PATTERN = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def substitute_variables(text, variables):
    """Safely replace {{var_name}} placeholders in a string without code evaluation."""
    if not isinstance(text, str) or not variables:
        return text

    def _replace(match):
        key = match.group(1)
        if key in variables and variables[key] is not None:
            return str(variables[key])
        return match.group(0)

    return VAR_PATTERN.sub(_replace, text)


def substitute_value(value, variables):
    """Recursively substitute {{var_name}} placeholders in dicts, lists, and strings."""
    if not variables:
        return value
    if isinstance(value, str):
        return substitute_variables(value, variables)
    if isinstance(value, dict):
        return {k: substitute_value(v, variables) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute_value(item, variables) for item in value]
    return value


def extract_json_path(data, path):
    """Extract a value from nested dicts/lists using dot notation (e.g. 'data.token' or 'items.0.id')."""
    if not path:
        return None
    current = data
    for part in str(path).split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit():
            idx = int(part)
            if 0 <= idx < len(current):
                current = current[idx]
            else:
                return None
        else:
            return None
    return current


def apply_extraction_rules(response_body, extraction_rules, variables):
    """Parse JSON response_body and extract variables according to extraction_rules."""
    if not extraction_rules or not response_body:
        return variables

    try:
        data = json.loads(response_body)
    except (TypeError, ValueError):
        return variables

    for var_name, json_path in extraction_rules.items():
        extracted = extract_json_path(data, json_path)
        if extracted is not None:
            variables[var_name] = extracted

    return variables
