"""What each reviewer does now, without this assistant, rated by the same person on the same statements."""
from would_they_use_it.interface import reader

ALTERNATIVE = True    # what is measured is what people decide, so no live code is wrapped


def build(meter):
    return reader("usual_way")
