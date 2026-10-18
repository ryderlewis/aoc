from importlib import import_module


def factory(*, day, part, filename):
    module = import_module(f".day{day:02}", package=__package__)
    cls = getattr(module, f"Day{day:02}")
    return cls(filename=filename, part=part)
