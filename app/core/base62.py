ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)
ID_OFFSET = 14_776_336


def encode_base62(num: int) -> str:
    value = num + ID_OFFSET
    if value == 0:
        return ALPHABET[0]

    chars: list[str] = []
    while value > 0:
        value, remainder = divmod(value, BASE)
        chars.append(ALPHABET[remainder])

    return "".join(reversed(chars))