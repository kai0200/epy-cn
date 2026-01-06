import unicodedata
from typing import List, Generator

def get_char_width(char: str) -> int:
    """Return the column width of a character."""
    if unicodedata.east_asian_width(char) in ('W', 'F'):
        return 2
    return 1

def get_str_width(text: str) -> int:
    """Return the total column width of a string."""
    return sum(get_char_width(c) for c in text)

def _tokenize(text: str) -> Generator[str, None, None]:
    """
    Split text into atoms for wrapping.
    - CJK characters are individual atoms.
    - Consecutive non-CJK non-space characters are grouped as words.
    - Spaces are individual atoms.
    """
    current_word = []
    
    for char in text:
        w = get_char_width(char)
        if w == 2: # CJK or Wide
            if current_word:
                yield "".join(current_word)
                current_word = []
            yield char
        elif char == ' ':
            if current_word:
                yield "".join(current_word)
                current_word = []
            yield char
        else:
            current_word.append(char)
            
    if current_word:
        yield "".join(current_word)

def wrap_text(text: str, width: int, initial_indent: str = "", subsequent_indent: str = "") -> List[str]:
    """
    Wrap text to the specified width, accounting for double-width characters.
    """
    if not text:
        return [initial_indent]

    tokens = list(_tokenize(text))
    lines = []
    
    current_line_str = initial_indent
    current_width = get_str_width(initial_indent)
    sub_indent_width = get_str_width(subsequent_indent)
    
    # Flag to force at least one token per line to avoid infinite loops if width is too small
    is_line_empty = True 
    if current_width > 0:
        is_line_empty = False

    for token in tokens:
        token_width = get_str_width(token)
        
        # If token fits
        if current_width + token_width <= width:
            current_line_str += token
            current_width += token_width
            is_line_empty = False
        else:
            # Doesn't fit.
            # If line is empty (just indent), we MUST add it anyway to avoid empty line loop,
            # unless the token itself is wider than width? 
            # If line is not empty, we wrap.
            
            if is_line_empty:
                # Force add
                current_line_str += token
                # Then wrap immediately? 
                # Usually we just let it be a long line or wrap at next token.
                current_width += token_width
                is_line_empty = False
            else:
                # Wrap
                # If token is space, just ignore it at wrap point
                if token == ' ':
                    continue
                
                lines.append(current_line_str)
                current_line_str = subsequent_indent + token
                current_width = sub_indent_width + token_width
                is_line_empty = False
                
    if current_line_str or (not lines): # Add last line if exists or if input was empty (handled at start)
        lines.append(current_line_str)
        
    return lines

def center_text(text: str, width: int) -> str:
    text_width = get_str_width(text)
    if text_width >= width:
        return text
    
    padding = width - text_width
    left_pad = padding // 2
    right_pad = padding - left_pad
    return " " * left_pad + text + " " * right_pad
