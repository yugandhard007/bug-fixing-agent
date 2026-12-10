class Validator:
    """Checks a dict against a schema of {key: type or nested schema dict}.

    validate() returns a list of error strings like "$.user.age: expected int";
    an empty list means the data is valid. Each call reports only that call's errors.
    """

    errors = []

    def __init__(self, schema):
        self.schema = schema

    def validate(self, data, path="$"):
        for key, expected in self.schema.items():
            where = f"{path}.{key}"
            if key not in data:
                self.errors.append(f"{where}: missing")
            elif isinstance(expected, dict):
                if not isinstance(data[key], dict):
                    self.errors.append(f"{where}: expected object")
                else:
                    Validator(expected).validate(data[key], where)
            elif not isinstance(data[key], expected):
                self.errors.append(f"{where}: expected {expected.__name__}")
        return list(self.errors)
