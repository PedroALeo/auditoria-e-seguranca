from random import randint


def gen(seed: list[int]):
    # middle square
    seed_len = len(seed)
    target_len = seed_len * 4

    cp_list = list(seed)
    str_bytes = "".join(map(str, cp_list))
    int_str_bytes = int(str_bytes, 2)

    while True:
        int_str_bytes = int_str_bytes * int_str_bytes
        if len(str(int_str_bytes)) < 4:
            continue

        str_int_bytes = str(int_str_bytes)
        sliced_str = str_int_bytes[1:-1]
        int_bytes = int(sliced_str, 10)

        bin_num = bin(int_bytes)
        bin_num = bin_num[2:]

        if len(bin_num) < target_len:
            continue

        if len(bin_num) == target_len:
            list_of_ints = [int(char) for char in bin_num]
            return list_of_ints

        dif = len(bin_num) - target_len
        list_of_ints = [int(char) for char in bin_num[:-dif]]
        return list_of_ints


def enc(k: list[int], m: list[str]):
    if len(k) != len(m):
        raise ValueError("Input lists must be of the same size.")

    return [a ^ b for a, b in zip(k, m)]


def dec(k: list[int], c: list[int]):
    if len(k) != len(c):
        raise ValueError("Input lists must be of the same size.")

    return [a ^ b for a, b in zip(k, c)]


def text_to_concatenated_binary(text: str) -> str:
    return "".join(f'{ord(char):08b}' for char in text)


def binary_to_text(bit_list: list[int]) -> str:
    if len(bit_list) % 8 != 0:
        raise ValueError("The length of the bit list must be a multiple of 8.")

    text_chars = []

    for i in range(0, len(bit_list), 8):
        chunk = bit_list[i: i+8]

        binary_string = "".join(map(str, chunk))

        char_code = int(binary_string, 2)

        text_chars.append(chr(char_code))

    return "".join(text_chars)


def main():
    message = "trabalho de bonobo infeliz"
    print("message:", message)
    bin_message = text_to_concatenated_binary(message)
    m = [int(char) for char in bin_message]
    print("m:", m)
    print("m len:", len(m))

    seed = []
    for i in range(int(len(m)/4)):
        random_int = randint(0, 1)
        seed.append(random_int)

    print("seed:", seed)
    print("seed len:", len(seed))

    K = gen(seed)

    print("K:", K)
    print("K len:", len(K))

    c = enc(K, m)

    print("c:", c)
    print("c len:", len(c))

    m_dec = dec(K, c)

    print("m_dec:", m_dec)
    print("m_dec len:", len(m_dec))

    dec_message = binary_to_text(m_dec)
    print("dec_message:", dec_message)


main()
