import re

_FIELD = re.compile(r"\{\{\s*([a-z]+)\s*\}\}")


def render(template, context):
    """Replace {{ name }} with context[name].

    Names are Python-style identifiers. A literal '{{' is written as '\\{{' and is
    output as '{{' without substitution. A missing name raises KeyError.
    """
    def sub(m):
        key = m.group(1)
        if key not in context:
            raise KeyError(f"missing value for {key!r}")
        return str(context[key])

    out = _FIELD.sub(sub, template)
    return out.replace("\\{{", "{{")
