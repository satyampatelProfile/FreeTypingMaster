# Keyboard layout mappings for Hindi typing layouts (Remington GAIL, Inscript, Krutidev)

# Remington GAIL Unicode mappings
# Maps English characters (normal and shifted) to Devanagari Unicode characters
REMINGTON_GAIL = {
    # Lowercase / Normal
    'a': 'ं', 'b': 'इ', 'c': 'म', 'd': 'क', 'e': 'म', 'f': 'ि', 'g': 'ह', 'h': 'ी',
    'i': 'प', 'j': 'र', 'k': 'ा', 'l': 'स', 'm': 'उ', 'n': 'द', 'o': 'व', 'p': 'च',
    'q': 'ु', 'r': 'त', 's': 'े', 't': 'ज', 'u': 'न', 'v': 'अ', 'w': 'ू', 'x': 'ग',
    'y': 'ल', 'z': '्र',
    
    # Uppercase / Shift
    'A': 'ँ', 'B': 'इः', 'C': 'ब्', 'D': 'क्', 'E': 'म्', 'F': 'थ', 'G': 'ळ', 'H': 'भ',
    'I': 'प्', 'J': 'श्र', 'K': 'ज्ञ', 'L': 'स्', 'M': 'ऊ', 'N': 'ध्', 'O': 'व्', 'P': 'च्',
    'Q': 'फ', 'R': 'त्', 'S': 'ै', 'T': 'ज्', 'U': 'न्', 'V': 'अं', 'W': 'ॅ', 'X': 'ग्',
    'Y': 'ल्', 'Z': 'र्',
    
    # Numbers and symbols
    '0': '०', '1': '१', '2': '२', '3': '३', '4': '४', '5': '५', '6': '६', '7': '७', '8': '८', '9': '९',
    '-': '-', '=': 'ृ',
    ')': 'ऋ', '!': '!', '@': '्र', '#': 'रु', '$': '+', '%': 'ः', '^': '‘‘', '&': '’’', '*': 'द्व', '(': 'त्र',
    '_': 'ष', '+': '्',
    
    '[': 'ख', ']': ',,', '\\': '.', ';': 'य', "'": 'श', ',': 'ए', '.': 'ो', '/': 'ध',
    '{': 'ख्', '}': 'द्व', '|': 'ध', ':': 'य्', '"': 'श्', '<': 'एः', '>': 'ौ', '?': 'घ',
    '`': '`', '~': '~'
}

# Krutidev 010 mappings
# Since Krutidev is a legacy mapping, we map English characters to the Unicode representations that look correct.
# In Krutidev, typing keys creates specific characters that map identically to Remington GAIL Unicode (with minor differences)
KRUTIDEV = {
    # Lowercase / Normal
    'a': 'ं', 'b': 'इ', 'c': 'म', 'd': 'क', 'e': 'म', 'f': 'ि', 'g': 'ह', 'h': 'ी',
    'i': 'प', 'j': 'र', 'k': 'ा', 'l': 'स', 'm': 'उ', 'n': 'द', 'o': 'व', 'p': 'च',
    'q': 'ु', 'r': 'त', 's': 'े', 't': 'ज', 'u': 'न', 'v': 'अ', 'w': 'ू', 'x': 'ग',
    'y': 'ल', 'z': '्र',
    
    # Uppercase / Shift
    'A': 'ँ', 'B': 'इः', 'C': 'ब्', 'D': 'क्', 'E': 'म्', 'F': 'थ', 'G': 'ळ', 'H': 'भ',
    'I': 'प्', 'J': 'श्र', 'K': 'ज्ञ', 'L': 'स्', 'M': 'ऊ', 'N': 'ध्', 'O': 'व्', 'P': 'च्',
    'Q': 'फ', 'R': 'त्', 'S': 'ै', 'T': 'ज्', 'U': 'न्', 'V': 'अं', 'W': 'ॅ', 'X': 'ग्',
    'Y': 'ल्', 'Z': 'र्',
    
    # Numbers and symbols
    '0': '०', '1': '१', '2': '२', '3': '३', '4': '४', '5': '५', '6': '६', '7': '७', '8': '८', '9': '९',
    '-': '-', '=': 'ृ',
    ')': 'ऋ', '!': '!', '@': '्र', '#': 'रु', '$': '+', '%': 'ः', '^': '‘‘', '&': '’’', '*': 'द्व', '(': 'त्र',
    '_': 'ष', '+': '्',
    
    '[': 'ख', ']': ',,', '\\': '.', ';': 'य', "'": 'श', ',': 'ए', '.': 'ो', '/': 'ध',
    '{': 'ख्', '}': 'द्व', '|': 'ध', ':': 'य्', '"': 'श्', '<': 'एः', '>': 'ौ', '?': 'घ',
    '`': '`', '~': '~'
}

# Devanagari Inscript Mappings
INSCRIPT = {
    # Lowercase / Normal
    'a': 'ो', 'b': 'व', 'c': 'म', 'd': '्', 'e': 'ा', 'f': 'ि', 'g': 'ु', 'h': 'प',
    'i': 'ग', 'o': 'द', 'p': 'ज', 'q': 'ौ', 'r': 'ी', 's': 'े', 't': 'ू', 'u': 'ह',
    'v': 'न', 'w': 'ै', 'x': 'ग', 'y': 'ब', 'z': 'श',
    'j': 'र', 'k': 'क', 'l': 'त', ';': 'च', "'": 'ट',
    '[': 'ड', ']': 'ढ', '\\': 'ॉ', ',': 'ए', '.': 'ो', '/': 'य', # wait, let's verify some other inscript keys
    
    # Shifted
    'A': 'औ', 'B': 'व', 'C': 'म', 'D': 'अ', 'E': 'आ', 'F': 'इ', 'G': 'उ', 'H': 'फ',
    'I': 'घ', 'O': 'ध', 'P': 'झ', 'Q': 'ौ', 'R': 'ई', 'S': 'ऐ', 'T': 'ऊ', 'U': 'ङ',
    'V': 'ण', 'W': 'ै', 'X': 'ग', 'Y': 'भ', 'Z': 'ष',
    'J': 'श्र', 'K': 'ख', 'L': 'थ', ':': 'छ', '"': 'ठ',
    '{': 'ढ', '}': 'ञ', '|': 'ऑ', '<': 'ए', '>': 'ौ', '?': 'य',
    
    # Numbers and symbols
    '0': '०', '1': '१', '2': '२', '3': '३', '4': '४', '5': '५', '6': '६', '7': '७', '8': '८', '9': '९',
    '-': '-', '=': 'ृ',
    ')': 'ऋ', '!': '!', '@': '्र', '#': 'रु', '$': '+', '%': 'ः', '^': '‘‘', '&': '’’', '*': 'द्व', '(': 'त्र',
    '_': 'ष', '+': '्'
}

# Add standard missing lowercase in Inscript
inscript_extra = {
    'j': 'र', 'k': 'क', 'l': 'त', ';': 'च', "'": 'ट',
    'q': 'ौ', 'w': 'ै', 'e': 'ा', 'r': 'ी', 't': 'ू', 'y': 'ब', 'u': 'ह', 'i': 'ग', 'o': 'द', 'p': 'ज', '[': 'ड', ']': 'ढ',
    'a': 'ो', 's': 'े', 'd': '्', 'f': 'ि', 'g': 'ु', 'h': 'प',
    'z': 'श', 'x': 'य', 'c': 'म', 'v': 'न', 'b': 'व', 'n': 'ल', 'm': 'स', ',': ',', '.': '.', '/': 'य्',
    
    # Shifted Inscript Keys
    'Q': 'औ', 'W': 'ऐ', 'E': 'आ', 'R': 'ई', 'T': 'ऊ', 'Y': 'भ', 'U': 'ङ', 'I': 'घ', 'O': 'ध', 'P': 'झ', '{': 'क्ष', '}': 'त्र',
    'A': 'ओ', 'S': 'ए', 'D': 'अ', 'F': 'इ', 'G': 'उ', 'H': 'फ', 'J': 'र', 'K': 'ख', 'L': 'थ', ':': 'छ', '"': 'ठ',
    'Z': 'श', 'X': 'ष', 'C': 'ण', 'V': 'न', 'B': 'व', 'N': 'ळ', 'M': 'श', '<': '<', '>': '>', '?': '?'
}
INSCRIPT.update(inscript_extra)

def map_key(char, layout_name):
    """
    Given a character typed and the layout name, returns the character to display.
    """
    if not char:
        return ""
    if layout_name == "English":
        return char
    elif "Remington GAIL" in layout_name:
        return REMINGTON_GAIL.get(char, char)
    elif "Inscript" in layout_name:
        return INSCRIPT.get(char, char)
    elif "Krutidev" in layout_name:
        return KRUTIDEV.get(char, char)
    return char
