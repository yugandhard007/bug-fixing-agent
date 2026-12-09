from invoice.invoice import invoice_total


def test_whole_amounts():
    assert invoice_total([(100, "standard")]) == 118


def test_cents_are_kept():
    assert invoice_total([(9.99, "standard"), (20.0, "reduced")]) == 32.79
