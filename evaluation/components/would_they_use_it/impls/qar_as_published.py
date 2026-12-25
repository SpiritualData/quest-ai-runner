"""Quest AI Runner as it is: what each reviewer said after a week with one quest in a test account."""
from would_they_use_it.interface import reader

ALTERNATIVE = True    # what is measured is what people decide, so no live code is wrapped


def build(meter):
    return reader("assistant")
