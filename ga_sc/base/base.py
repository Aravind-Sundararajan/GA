def murmurhash2(key, length, seed):
    """
    MurmurHash2 implementation for hashing.

    Args:
        key: The key to hash
        length: Length of the key
        seed: Seed value for the hash

    Returns:
        The hash value
    """
    # MurmurHash2 constants
    m = 0x5bd1e995
    r = 24

    # Initialize the hash to a 'random' value
    h = seed ^ length

    # Mix 4 bytes at a time into the hash
    while length >= 4:
        k = (key[0] | (key[1] << 8) | (key[2] << 16)
             | (key[3] << 24)) & 0xffffffff

        k = (k * m) & 0xffffffff
        k ^= (k >> r) & 0xffffffff
        k = (k * m) & 0xffffffff

        h = (h * m) & 0xffffffff
        h ^= k

        key = key[4:]
        length -= 4

    # Handle the last few bytes of the input array
    if length == 3:
        h ^= key[2] << 16
    if length >= 2:
        h ^= key[1] << 8
    if length >= 1:
        h ^= key[0]
        h = (h * m) & 0xffffffff

    # Do a few final mixes of the hash to ensure the last few
    # bytes are well-incorporated
    h ^= (h >> 13) & 0xffffffff
    h = (h * m) & 0xffffffff
    h ^= (h >> 15) & 0xffffffff

    return h
