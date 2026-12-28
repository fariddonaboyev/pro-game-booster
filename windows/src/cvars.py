"""PUBG Mobile UserCustom.ini +CVars encode/decode (Android ilovadagi bilan bir xil shifr)."""

ENC = {
    '1': '48', '2': '4B', '3': '4A', '4': '4D', '5': '4C', '6': '4F', '7': '4E',
    '8': '41', '9': '40', '0': '49',
    'A': '38', 'B': '3B', 'C': '3A', 'D': '3D', 'E': '3C', 'F': '3F', 'G': '3E',
    'H': '31', 'I': '30', 'J': '33', 'K': '32', 'L': '35', 'M': '34', 'N': '37',
    'O': '36', 'P': '29', 'Q': '28', 'R': '2B', 'S': '2A', 'T': '2D', 'U': '2C',
    'V': '2F', 'W': '2E', 'X': '21', 'Y': '20', 'Z': '23',
    'a': '18', 'b': '1B', 'c': '1A', 'd': '1D', 'e': '1C', 'f': '1F', 'g': '1E',
    'h': '11', 'i': '10', 'j': '13', 'k': '12', 'l': '15', 'm': '14', 'n': '17',
    'o': '16', 'p': '09', 'q': '08', 'r': '0B', 's': '0A', 't': '0D', 'u': '0C',
    'v': '0F', 'w': '0E', 'x': '01', 'y': '00', 'z': '03',
    '=': '44', '.': '57',
}

DEC = {v: k for k, v in ENC.items()}


def encode(plain: str) -> str:
    return ''.join(ENC[c] for c in plain if c in ENC)


def decode(encoded: str) -> str:
    out = []
    for i in range(0, len(encoded) - 1, 2):
        out.append(DEC.get(encoded[i:i + 2], '?'))
    return ''.join(out)


def encode_line(key_value: str) -> str:
    return "+CVars=" + encode(key_value)


def decode_line(line: str):
    if not line.startswith("+CVars="):
        return None
    try:
        return decode(line[len("+CVars="):].strip())
    except Exception:
        return None


def apply_cvars(ini_content: str, want: dict) -> str:
    """INI matnida kerakli CVar kalitlarini yangilaydi yoki qo'shadi."""
    lines = ini_content.splitlines()
    out = []
    handled = set()
    in_scalability = False
    last_cvars_index = -1

    for line in lines:
        trimmed = line.strip()
        if trimmed.startswith('['):
            in_scalability = trimmed.lower() == '[scalabilitygroups]'
        if in_scalability and trimmed.startswith('+CVars='):
            decoded = decode_line(trimmed)
            if decoded and '=' in decoded:
                key = decoded.split('=', 1)[0]
                if key in want:
                    out.append(encode_line(f"{key}={want[key]}"))
                    handled.add(key)
                    last_cvars_index = len(out) - 1
                    continue
            last_cvars_index = len(out)
        out.append(line)

    missing = {k: v for k, v in want.items() if k not in handled}
    if missing:
        new_lines = [encode_line(f"{k}={v}") for k, v in missing.items()]
        if '[ScalabilityGroups]' not in ini_content:
            out.append('[ScalabilityGroups]')
            out.extend(new_lines)
        else:
            insert_at = last_cvars_index + 1 if last_cvars_index >= 0 else len(out)
            out[insert_at:insert_at] = new_lines

    return '\n'.join(out) + '\n'
