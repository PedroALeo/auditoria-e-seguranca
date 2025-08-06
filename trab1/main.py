import itertools
from collections import defaultdict
import os


def gen(seed: list[int]) -> list[int]:
    k = []

    h1 = 13
    h2 = 21
    h3 = 42
    h4 = 78
    h5 = 51

    for i, bit in enumerate(seed):
        novo_bit1 = ((bit * h1) + (i * h2) + 1) % 2

        novo_bit2 = (((bit << i) | (i >> (bit + 1))) ^ h3) % 2

        novo_bit3 = (bit ^ i ^ h4) % 2

        novo_bit4 = ((bit | i) & (h1 ^ i) & (bit ^ i ^ h5)) % 2

        k.extend([novo_bit1, novo_bit2, novo_bit3, novo_bit4])

    return k


def split_list(lst: list[int], n: int) -> list[list[int]]:
    t = int(len(lst) / n)

    result = []
    for i in range(n):
        st = i * t
        fs = st + t

        result.append(lst[st:fs])

    return result


def enc(k: list[int], m: list[str]) -> list[int]:
    split_k = split_list(k, int(len(k)/2))
    split_m = split_list(m, int(len(m)/2))

    split_c = []

    for i in range(len(split_k)):
        ilst = []
        for j in range(len(split_k[i])):
            if i == 0:
                ilst.append(split_m[i][j] ^ split_k[i][j])
                continue
            inter_xor = split_m[i][j] ^ split_c[i-1][j]
            ilst.append(inter_xor ^ split_k[i][j])

        split_c.append(ilst)

    c = list(itertools.chain.from_iterable(split_c))
    return c


def dec(k: list[int], c: list[int]):
    split_k = split_list(k, int(len(k)/2))
    split_c = split_list(c, int(len(c)/2))

    split_m = []

    for i in range(len(split_k)):
        ilst = []
        for j in range(len(split_k[i])):
            if i == 0:
                ilst.append(split_c[i][j] ^ split_k[i][j])
                continue

            inter_xor = split_c[i][j] ^ split_k[i][j]
            ilst.append(inter_xor ^ split_c[i-1][j])
        split_m.append(ilst)

    m = list(itertools.chain.from_iterable(split_m))
    return m


def text_to_concatenated_binary(text: str) -> list[int]:
    str_bin = "".join(f'{ord(char):08b}' for char in text)
    return [int(char) for char in str_bin]


def binary_to_text(bit_list: list[int]) -> str:
    text_chars = []

    for i in range(0, len(bit_list), 8):
        chunk = bit_list[i: i+8]

        binary_string = "".join(map(str, chunk))

        char_code = int(binary_string, 2)

        text_chars.append(chr(char_code))

    return "".join(text_chars)


def calc_hamming_dist(l1: list[int], l2: list[int]) -> int:
    dist = 0
    for byte1, byte2 in zip(l1, l2):
        dif_bits = byte1 ^ byte2
        dist += bin(dif_bits).count('1')
    return dist


def invert_bit(l_bits: list[int], pos: int) -> list[int]:
    if not 0 <= pos < len(l_bits):
        raise IndexError("Posição para inverter bit fora do alcance da lista.")
    l_cp = list(l_bits)
    l_cp[pos] ^= 1
    return l_cp


def equivalent_keys(m: list[int], n_tests: int, seed_len_bits: int):
    print("\n--- 2. INICIANDO TESTE DE CHAVES EQUIVALENTES ---")
    total_c = defaultdict(list)
    for _ in range(n_tests):
        seed_bytes = os.urandom(seed_len_bits // 8)
        seed_o = [int(bit)
                  for byte in seed_bytes for bit in f'{byte:08b}']
        k = gen(seed_o)
        c = enc(k, m)
        total_c[tuple(c)].append(k)
    hits = sum(1 for k in total_c.values()
               if len(k) > 1)
    print(f"Total de chaves testadas: {n_tests}")
    print(f"Total de cifras únicas geradas: {len(total_c)}")
    print(
        f"Número de colisões (cifras geradas por mais de uma chave): {hits}")
    if hits == 0:
        print("AVALIAÇÃO: Excelente! Nenhuma chave equivalente encontrada.")
    if hits <= n_tests // 2:
        print(f"AVALIAÇÃO: Bom. Foram encontradas {hits} equivalentes.")
    else:
        print(f"AVALIAÇÃO: Ruim. Foram encontradas {hits} equivalentes.")
    print("-" * 50)


def test_dif(k: list[int], m: list[int]):
    print("\n--- 3. INICIANDO TESTE DE DIFUSÃO (AVALANCHE NA MENSAGEM) ---")
    len_m = len(m)
    c = enc(k, m)
    dists = []
    for i in range(len_m):
        m_cp = list(m)
        byte_idx, bit_idx_in_byte = i // 8, 7 - (i % 8)
        m_cp[byte_idx] ^= (1 << bit_idx_in_byte)
        c_mod = enc(k, m_cp)
        dists.append(calc_hamming_dist(c, c_mod))
    avg_dist = sum(dists) / len(dists)
    avg_percent = (avg_dist / (len(c) * 8)) * 100
    print(f"Alterado 1 bit da mensagem {len_m} vezes.")
    print(f"Média de bits alterados na cifra: {avg_dist:.2f}")
    print(f"Percentual médio de difusão: {avg_percent:.2f}%")
    if 45 <= avg_percent <= 55:
        print("AVALIAÇÃO: Excelente! O efeito avalanche é próximo do ideal (50%).")
    else:
        print("AVALIAÇÃO: Ruim. O efeito avalanche está longe do ideal de 50%.")
    print("-" * 50)


def test_conf(seed: list[int], m: list[int]):
    print("\n--- 4. INICIANDO TESTE DE CONFUSÃO (AVALANCHE NA CHAVE) ---")
    k = gen(seed)
    c = enc(k, m)
    dists = []
    for i in range(len(seed)):
        seed_mod = invert_bit(seed, i)
        k_mod = gen(seed_mod)
        c_mod = enc(k_mod, m)
        dists.append(calc_hamming_dist(c, c_mod))
    avg_dist = sum(dists) / len(dists)
    avg_percent = (avg_dist / (len(c) * 8)) * 100
    print(f"Alterado 1 bit da seed {len(seed)} vezes.")
    print(f"Média de bits alterados na cifra: {avg_dist:.2f}")
    print(f"Percentual médio de confusão: {avg_percent:.2f}%")
    if 45 <= avg_percent <= 55:
        print("AVALIAÇÃO: Excelente! A alteração na seed causa um bom efeito avalanche.")
    else:
        print("AVALIAÇÃO: Ruim. A alteração na seed tem baixo impacto na cifra.")
    print("-" * 50)


def main():
    # --- 1. DEMONSTRAÇÃO DO FLUXO PRINCIPAL ---
    print("="*20, "1. DEMONSTRAÇÃO DO FLUXO DE CIFRAGEM", "="*20)

    TAMANHO_SEED_BITS = 1024
    MENSAGEM_ORIGINAL = "A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades.A tarde do dia seis de agosto de 2025 avanca com tranquilidades."
    print(f"Mensagem original: {MENSAGEM_ORIGINAL}")

    m = text_to_concatenated_binary(MENSAGEM_ORIGINAL)
    # print(f"Mensagem original binária: {m}")
    # print("len(m) = ", len(m))

    seed_bytes_inicial = os.urandom(TAMANHO_SEED_BITS // 8)
    seed = [int(bit) for byte in seed_bytes_inicial for bit in f'{byte:08b}']
    print(f"Seed Original ({len(seed)} bits) gerada.")

    print("Gerando chave com a função gen()...")
    k = gen(seed)
    # print(f"Chave Gerada ({len(k)} bytes): {k}")

    print("\nCifrando a mensagem...")
    c = enc(k, m)
    # print(f"Texto Cifrado (lista de ints): {c}")

    print("\nDecifrando a mensagem...")
    texto_recuperado = dec(k, c)
    # print(f"Texto Recuperado: '{texto_recuperado}'")

    if MENSAGEM_ORIGINAL == binary_to_text(texto_recuperado):
        print("\nSUCESSO! O ciclo de cifragem/decifragem funcionou corretamente.")
    else:
        print("\nFALHA! A mensagem recuperada é diferente da original.")

    # --- 2. EXECUÇÃO DOS TESTES DE AVALIAÇÃO ---
    print("\n\n", "="*23, "2. AVALIAÇÃO CRIPTOGRÁFICA", "="*23)

    # Teste 2: Chaves Equivalentes
    equivalent_keys(
        m=m,
        n_tests=4096,
        seed_len_bits=TAMANHO_SEED_BITS
    )

    # Teste 3: Difusão
    test_dif(
        k=k,
        m=m
    )

    test_conf(
        seed=seed,
        m=m
    )


main()
