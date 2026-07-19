from secrets import token_urlsafe


def tokenize(s, delimiters: str = " "):
    """
    Tokenize a string based on specified delimiters.

    Args:
        s: The string to tokenize
        delimiters: String containing delimiter characters (default: space)

    Returns:
        List of tokens (non-empty strings) or None if input is invalid
    """
    if s is None:
        return None

    if not s:
        return []

    tokens = []
    current_token = ""

    for char in s:
        if char in delimiters:
            if current_token:
                tokens.append(current_token)
                current_token = ""
        else:
            current_token += char

    if current_token:
        tokens.append(current_token)

    return tokens


def tokenizeCSV(s, tokens=None):
    """
    Tokenize a CSV string, handling quoted fields and commas.

    Args:
        s: The CSV string to tokenize
        tokens: Optional list to append tokens to (default: None)

    Returns:
        List of tokens (CSV fields) or None if input is invalid
    """
    if s is None:
        return None

    if tokens is None:
        tokens = []

    if not s:
        return tokens

    current_token = ""
    in_quotes = False
    i = 0

    while i < len(s):
        char = s[i]

        if char == '"':
            if in_quotes:
                # Check for escaped quote
                if i + 1 < len(s) and s[i + 1] == '"':
                    current_token += '"'
                    i += 1  # Skip the next quote
                else:
                    in_quotes = False
            else:
                in_quotes = True
        elif char == ',' and not in_quotes:
            tokens.append(current_token.strip())
            current_token = ""
        else:
            current_token += char

        i += 1

    # Add the last token (even if empty, to handle trailing commas)
    tokens.append(current_token.strip())

    return tokens


if __name__ == "__main__":
    # Test the tokenizer functions
    print("Testing tokenize function:")
    print(tokenize("hello world test"))
    print(tokenize("hello,world;test", ",;"))
    print(tokenize(""))
    print(tokenize("   multiple   spaces   "))
    print(tokenize(None))  # Should return None

    print("\nTesting tokenizeCSV function:")
    print(tokenizeCSV("1,2,3,4,5"))
    print(tokenizeCSV('"hello","world","test"'))
    print(tokenizeCSV('"hello,world","test",123'))
    print(tokenizeCSV('"quoted""quote",normal,field'))
    print(tokenizeCSV(""))
    print(tokenizeCSV(None))  # Should return None
