def int_param(value, default, minimum=0, maximum=None):
    """Parse an integer from user input, falling back to `default` when invalid."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    number = max(number, minimum)
    return number if maximum is None else min(number, maximum)
