import base64
import binascii
import re
import html
from urllib.parse import unquote



# 1. MORSE CODE: Morse patterns -> characters
MORSE_CODES = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",

    "-----": "0", ".----": "1", "..---": "2",
    "...--": "3", "....-": "4", ".....": "5",
    "-....": "6", "--...": "7", "---..": "8",
    "----.": "9",

    ".-.-.-": ".", "--..--": ",", "..--..": "?",
    "-.-.--": "!", "-..-.": "/", "-.--.": "(",
    "-.--.-": ")", ".-...": "&", "---...": ":",
    "-.-.-.": ";", "-...-": "=", ".-.-.": "+",
    "-....-": "-", "..--.-": "_", ".-..-.": '"',
    ".----.": "'", "...-..-": "$", ".--.-.": "@",
}


def decode_morse(message):
    words = message.strip().split(" / ")
    result = []

    for word in words:
        if not word.strip():
            result.append("")
            continue

        decoded_word = []

        for code in word.split():
            if code not in MORSE_CODES:
                raise ValueError(f"Unknown Morse code: {code}")

            decoded_word.append(MORSE_CODES[code])

        result.append("".join(decoded_word))

    # Standard Morse code does not preserve letter case.
    return " ".join(result)


# 2. BINARY: 8-bit bytes -> UTF-8 text
def decode_binary(message):
    bits = message.strip()

    if not bits:
        return ""

    if re.search(r"[^01\s]", bits):
        raise ValueError("Binary can contain only 0 and 1.")

    # Accept bytes separated by spaces or one continuous bit string.
    if " " in bits or "\n" in bits or "\t" in bits:
        groups = bits.split()
        if any(len(group) != 8 for group in groups):
            raise ValueError("Each binary group must contain 8 bits.")
    else:
        if len(bits) % 8 != 0:
            raise ValueError("Binary length must be a multiple of 8 bits.")
        groups = [
            bits[i:i + 8] for i in range(0, len(bits), 8)
        ]

    data = bytes(int(group, 2) for group in groups)
    return data.decode("utf-8")


# 3. BASE64: Base64 text -> UTF-8 text
def decode_base64(message):
    cleaned = re.sub(r"\s+", "", message)

    try:
        data = base64.b64decode(cleaned, validate=True)
        return data.decode("utf-8")
    except (binascii.Error, UnicodeDecodeError) as error:
        raise ValueError("Invalid Base64 or decoded data is not UTF-8 text.") from error


# 4. HEXADECIMAL: hex bytes -> UTF-8 text
def decode_hex(message):
    cleaned = re.sub(r"\s+", "", message)

    if cleaned.lower().startswith("0x"):
        cleaned = cleaned[2:]

    if not cleaned:
        return ""

    if not re.fullmatch(r"[0-9a-fA-F]+", cleaned):
        raise ValueError("Hexadecimal can contain only 0-9 and A-F.")

    if len(cleaned) % 2 != 0:
        raise ValueError("Hexadecimal must contain pairs of digits.")

    try:
        data = bytes.fromhex(cleaned)
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Decoded hexadecimal is not valid UTF-8 text.") from error


# 5. CAESAR CIPHER
def decode_caesar(message, shift=3):
    result = ""

    for char in message:
        if "A" <= char <= "Z":
            result += chr((ord(char) - ord("A") - shift) % 26 + ord("A"))
        elif "a" <= char <= "z":
            result += chr((ord(char) - ord("a") - shift) % 26 + ord("a"))
        else:
            result += char

    return result


# 6. ROT13
def decode_rot13(message):
    return decode_caesar(message, 13)


# 7. ASCII / UNICODE CODE POINTS
def decode_ascii(message):
    try:
        numbers = [int(n) for n in message.split()]
        if any(n < 0 or n > 0x10FFFF or 0xD800 <= n <= 0xDFFF
               for n in numbers):
            raise ValueError("Invalid Unicode code point.")
        return "".join(chr(n) for n in numbers)
    except ValueError as error:
        raise ValueError("Enter valid decimal character codes separated by spaces.") from error


# 8. URL ENCODING
def decode_url(message):
    return unquote(message, encoding="utf-8", errors="strict")


# 9. HTML ENTITIES
def decode_html(message):
    return html.unescape(message)


# 10. VIGENERE CIPHER
def decode_vigenere(message, key):
    if not key or not key.isalpha() or not key.isascii():
        raise ValueError("Key must contain ASCII letters only.")

    result = []
    key_index = 0

    for char in message:
        if char.isascii() and char.isalpha():
            shift = ord(key[key_index % len(key)].upper()) - ord("A")
            base = ord("A") if char.isupper() else ord("a")
            result.append(chr((ord(char) - base - shift) % 26 + base))
            key_index += 1
        else:
            result.append(char)

    return "".join(result)


# 11. BACON'S CIPHER (traditional 24-letter alphabet)
def decode_bacon(message):
    cleaned = "".join(char.upper() for char in message if char.upper() in "AB")

    if len(cleaned) % 5 != 0:
        raise ValueError("Bacon's cipher requires groups of 5 A/B characters.")

    alphabet = "ABCDEFGHIKLMNOPQRSTUWXYZ"
    result = []

    for i in range(0, len(cleaned), 5):
        group = cleaned[i:i + 5]
        value = int(group.replace("A", "0").replace("B", "1"), 2)
        if value >= len(alphabet):
            raise ValueError(f"Invalid Bacon group: {group}")
        result.append(alphabet[value])

    return "".join(result)


# 12. NATO PHONETIC ALPHABET
def decode_nato(message):
    nato = {
        "ALPHA": "A", "BRAVO": "B", "CHARLIE": "C",
        "DELTA": "D", "ECHO": "E", "FOXTROT": "F",
        "GOLF": "G", "HOTEL": "H", "INDIA": "I",
        "JULIETT": "J", "KILO": "K", "LIMA": "L",
        "MIKE": "M", "NOVEMBER": "N", "OSCAR": "O",
        "PAPA": "P", "QUEBEC": "Q", "ROMEO": "R",
        "SIERRA": "S", "TANGO": "T", "UNIFORM": "U",
        "VICTOR": "V", "WHISKEY": "W", "XRAY": "X",
        "YANKEE": "Y", "ZULU": "Z",
    }

    result = []

    for word in message.split():
        upper = word.upper()

        if upper in nato:
            result.append(nato[upper])
        elif word == "/":
            result.append(" ")
        else:
            raise ValueError(f"Unknown NATO word: {word}")

    return "".join(result)



# MAIN DECODER: choose which format to decode
def decode(message, mode, key=None, shift=3):
    mode = mode.strip().lower()

    decoders = {
        "morse": lambda: decode_morse(message),
        "binary": lambda: decode_binary(message),
        "base64": lambda: decode_base64(message),
        "hex": lambda: decode_hex(message),
        "hexadecimal": lambda: decode_hex(message),
        "caesar": lambda: decode_caesar(message, shift),
        "rot13": lambda: decode_rot13(message),
        "ascii": lambda: decode_ascii(message),
        "unicode": lambda: decode_ascii(message),
        "url": lambda: decode_url(message),
        "html": lambda: decode_html(message),
        "vigenere": lambda: decode_vigenere(message, key or ""),
        "bacon": lambda: decode_bacon(message),
        "nato": lambda: decode_nato(message),
    }

    if mode not in decoders:
        raise ValueError(f"Unsupported decoding format: {mode}")
    return decoders[mode]()

