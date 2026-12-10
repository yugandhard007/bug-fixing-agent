SUPPLIERS = {"acme": "default", "globex": "imported"}


def supplier_type(name):
    return SUPPLIERS.get(name, "default")
