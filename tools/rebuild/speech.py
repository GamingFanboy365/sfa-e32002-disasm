"""Decodes the speech of MPEG.bin (MPEG-2 layer III, one channel) and writes the sound streams of the 2002 program.
The code tables and the window are numbers of the standard, taken from dr_mp3/minimp3 (public domain)."""
import math
import struct
from operator import mul

CODES = {   # table: for each pair of values the bits of its code with a 1 in front, hexadecimal
    1: "3 9 5 8",
    2: "3 a 41 b 9 21 23 22 40",
    3: "7 6 41 9 5 21 23 22 40",
    5: "3 a 46 85 b 9 44 84 47 45 87 101 86 41 81 100",
    6: "f b 25 81 e 6 13 22 15 14 24 41 43 23 42 80",
    7: "3 a 4a 113 110 20a b 13 47 8a 85 103 4b 24 8d 111 108 204 8c 8b 112 20f 20b 202 87 86 109 20e 203 401 106 104 205 403 402 400",
    8: "7 c 46 112 10c 205 d 5 12 110 109 103 47 13 45 10e 107 203 113 111 10f 20d 20a 404 10d 85 108 20b 405 401 20c 104 204 201 801 800",
    9: "f d 29 4e 10f 207 e c 15 25 46 107 17 16 28 48 88 105 4f 26 49 8a 85 101 8b 47 89 86 104 201 10e 84 106 102 206 200",
    10: "3 a 4a 117 223 21e 20c 411 b 13 48 8c 112 215 10c 107 4b 49 8f 115 220 428 213 206 8e 8d 116 222 42e 417 212 407 114 113 221 42f 41b 416 409 "
        "403 21f 216 429 41a 815 814 405 803 10e 10d 20a 40b 410 406 805 801 209 108 207 408 404 804 802 800",
    11: "7 c 2a 98 122 221 115 20f d b 14 4a 120 111 8b 10a 2b 27 4d 92 11e 21f 114 105 99 4b 93 23b 11b 412 10c 205 123 121 11f 23a 21e 410 207 405 "
        "11c 11a 220 413 411 80f 408 80e 10e 8c 89 10d 20e 409 404 401 10b 84 106 206 406 403 402 400",
    12: "19 e 30 a1 129 227 226 21a f d 16 29 97 90 11a 10b 31 17 2b 4e 95 11e 8a 107 51 2a 4f 4c 92 11c 10e 105 a0 4d 96 93 112 110 109 205 128 91 "
        "11f 11d 111 20d 104 202 11b 8c 8b 10f 10a 207 204 401 21b 10c 108 20c 206 203 201 400",
    13: "3 15 4e 95 122 233 22e 447 22a 434 844 834 1043 102c 202b 2013 b 14 4c 93 11f 11a 22c 221 21f 218 420 418 81f 1023 1016 100e 4f 4d 97 124 "
        "23b 231 44d 441 21d 428 41e 828 81b 1021 202a 2010 96 94 125 23d 238 44f 449 440 42b 84c 838 825 81a 101f 2019 200e 123 90 23c 239 461 44b "
        "872 85b 436 849 837 1029 1030 2035 2017 4018 23a 11b 232 460 44c 446 85d 854 84d 83a 104f 81d 204a 2031 4029 4011 22f 22d 44e 44a 873 85e "
        "85a 84f 845 1053 1047 1032 203b 2026 4024 400f 448 222 438 85f 85c 855 105b 105a 1056 1049 204d 2041 2033 402c 1002b 1002a 22b 114 21e 42c "
        "437 84e 848 1057 104e 103d 102e 2036 2025 401e 8014 8010 435 219 429 425 82c 83b 836 2051 1042 204c 2039 4036 4025 4012 10027 800b 423 421 "
        "41f 839 82a 1052 1048 2050 102f 203a 4037 2015 4016 801a 10026 20016 835 419 417 826 1046 103c 1033 1024 2037 201a 2022 4017 801b 800e 8009 "
        "10007 822 820 81c 1027 1031 204b 101e 2034 4030 4028 8034 801c 8012 10011 10009 10005 102d 815 1022 2040 2038 2032 4031 402d 401f 4013 400c "
        "800f 1000a 8007 10006 10003 2030 1017 1014 2027 2024 2023 8035 4015 4010 20017 800d 800a 8006 20001 10004 10002 1010 100f 2011 401b 4019 "
        "4014 801d 400b 8011 800c 10010 10008 80001 40001 80000 10001",
    15: "f 1c 32 b5 af 14c 27c 26c 259 47b 46c 877 86b 851 107a 203f 1d d 30 5b ae a4 13d 133 12a 246 234 453 441 429 83b 824 33 31 2f 58 a9 a2 13b "
        "130 128 240 232 44e 43e 850 838 821 5d 5c 59 ab a7 13f 137 25d 24c 23b 45d 448 436 84b 832 81d b4 56 aa a8 143 139 25f 24f 248 239 459 445 "
        "431 842 82e 81b 14d a5 a3 142 13a 134 25b 24a 23e 230 44f 43f 85a 83e 828 1026 27d a0 13c 138 132 25c 24e 241 237 457 447 433 849 833 1046 "
        "101e 26d 135 131 25e 258 24b 242 47a 45b 449 438 42a 840 82c 815 1019 25a 12b 129 24d 249 23f 238 45c 44d 442 42f 843 830 1035 1024 1014 247 "
        "122 243 23c 23a 231 458 44c 443 86a 847 836 826 1027 1017 100f 46d 235 233 22f 45a 452 43a 439 430 848 839 829 817 101b 203e 1009 456 22a "
        "228 225 446 440 434 42b 846 837 82a 819 101d 1012 100b 200b 876 444 21e 437 432 42e 84a 841 831 827 818 810 1016 100d 200e 2007 85b 42c 427 "
        "426 422 83f 834 82d 81f 1034 101c 1013 100e 1008 2009 2003 107b 83c 83a 835 82f 82b 820 816 1025 1018 1011 100c 200f 200a 1002 2001 1047 825 "
        "822 81e 81c 814 811 101a 1015 1010 100a 1006 2008 2006 2002 2000",
    16: "3 15 4e 12c 24a 23f 46e 45d 8ac 895 88a 10f2 10e1 10c3 2178 211 b 14 4c 94 123 23e 235 22f 453 44b 444 877 10c9 86b 10cf 109 4f 4d 97 126 "
        "243 23a 467 45a 8a1 448 87f 875 86e 10d1 10ce 210 12d 95 127 245 240 472 463 457 89e 88c 10fc 10d4 10c7 2183 216d 41a 24b 124 244 241 473 "
        "465 8b3 8a4 89b 1108 10f6 10e2 218b 217e 216a 209 242 11e 23b 238 466 8b9 8ad 1109 88e 10fd 10e8 2190 2184 217a 41bd 410 46f 236 234 464 8b8 "
        "8b2 8a0 885 1101 10f4 10e4 10d9 2181 216e 42cb 40a 462 230 45b 458 8a5 89d 894 1105 10f8 2197 218d 2174 217c 8379 8374 408 455 454 451 89f "
        "89c 88f 1104 10f9 21ab 2191 2188 217f 42d7 42c9 42c4 407 89a 44c 449 88d 883 1100 10f5 21aa 2196 218a 2180 42df 2167 42c6 2160 80b 88b 881 "
        "443 87d 10f7 10e9 10e5 10db 2189 42e7 42e1 42d0 8375 8372 41b7 404 10f3 878 876 873 10e3 10df 218c 42ea 42e6 42e0 42d1 42c8 42c2 20df 41b4 "
        "806 10ca 10e0 10de 10da 10d8 2185 2182 217d 216c 8378 41bb 42c3 41b8 41b5 106c0 804 42eb 10d3 10d2 10d0 2172 217b 42de 42d3 42ca 106c7 8373 "
        "836d 836c 20d83 8361 802 2179 2171 866 10bb 42d6 42d2 2166 42c7 42c5 8362 106c6 8367 20d82 8366 41b2 800 20c 10a 107 20b 20a 411 40b 409 80d "
        "80c 80a 807 805 803 801 103",
    24: "1f 1d 6e d0 192 306 2f8 5b2 5aa a9d a8d a89 a6d a05 1408 258 1e 1c 35 66 c7 182 17a 2d8 2d1 2c6 547 559 53f 529 517 12a 6f 36 69 ca c4 180 "
        "178 2dd 2cf 2c2 2b6 554 53b 527 a1d 92 d1 67 cb c6 186 17d 174 2dc 2cc 2be 2b2 545 537 525 50f 90 193 c8 c5 187 17f 176 170 2d2 2c8 2bc 560 "
        "543 532 51d a1c 8e 307 c2 181 17e 177 172 2d6 2ca 2c0 2b4 555 53d 52d 519 506 8c 2f9 17b 179 175 171 2d7 2ce 2c3 2b9 55b 54a 534 523 510 a08 "
        "8a 5b3 173 16f 16d 2d3 2cb 2c4 2bb 561 54c 539 52a 51b a13 97d 111 5ab 2d4 2d0 2cd 2c9 2c1 2ba 2b1 2a9 540 52f 51e 50c a02 979 110 54f 2c7 "
        "2c5 2bf 2bd 2b5 2ae 54d 541 531 521 513 a09 97b 973 10b a9c 2b8 2b7 2b3 2af 558 54b 53a 530 522 515 a12 97f 975 96e 10a a8c 55a 2ab 2a8 2a4 "
        "53e 535 52b 51f 514 507 a01 977 970 96a 106 a88 542 53c 538 533 52e 524 51c 50d 505 a00 978 972 96c 967 104 a6c 52c 528 526 520 51a 511 50a "
        "a03 97c 976 971 96d 969 965 102 1409 518 516 512 50b 508 503 97e 97a 974 96f 96b 968 966 964 100 12b 94 93 91 8f 8d 8b 89 87 86 84 107 105 "
        "103 101 13",
}
LINBITS = [0] * 16 + [1, 2, 3, 4, 6, 8, 10, 13, 4, 5, 6, 7, 8, 9, 11, 13]
QUADS = "1 0101 0100 00101 0110 000101 00100 000100 0111 00011 00110 000000 00111 000010 000011 000001".split()
LONG = [6, 6, 6, 6, 6, 6, 8, 10, 12, 14, 16, 20, 24, 28, 32, 38, 46, 52, 60, 68, 58, 54]      # 22,050 Hz
SHORT = [4, 4, 4, 6, 6, 8, 10, 14, 18, 26, 32, 42, 18]
WINDOW = [
    -1, 26, -31, 208, 218, 401, -519, 2063, 2000, 4788, -5517, 7134, 5959, 35640, -39336, 74992,
    -1, 24, -35, 202, 222, 347, -581, 2080, 1952, 4425, -5879, 7640, 5288, 33791, -41176, 74856,
    -1, 21, -38, 196, 225, 294, -645, 2087, 1893, 4063, -6237, 8092, 4561, 31947, -43006, 74630,
    -1, 19, -41, 190, 227, 244, -711, 2085, 1822, 3705, -6589, 8492, 3776, 30112, -44821, 74313,
    -1, 17, -45, 183, 228, 197, -779, 2075, 1739, 3351, -6935, 8840, 2935, 28289, -46617, 73908,
    -1, 16, -49, 176, 228, 153, -848, 2057, 1644, 3004, -7271, 9139, 2037, 26482, -48390, 73415,
    -2, 14, -53, 169, 227, 111, -919, 2032, 1535, 2663, -7597, 9389, 1082, 24694, -50137, 72835,
    -2, 13, -58, 161, 224, 72, -991, 2001, 1414, 2330, -7910, 9592, 70, 22929, -51853, 72169,
    -2, 11, -63, 154, 221, 36, -1064, 1962, 1280, 2006, -8209, 9750, -998, 21189, -53534, 71420,
    -2, 10, -68, 147, 215, 2, -1137, 1919, 1131, 1692, -8491, 9863, -2122, 19478, -55178, 70590,
    -3, 9, -73, 139, 208, -29, -1210, 1870, 970, 1388, -8755, 9935, -3300, 17799, -56778, 69679,
    -3, 8, -79, 132, 200, -57, -1283, 1817, 794, 1095, -8998, 9966, -4533, 16155, -58333, 68692,
    -4, 7, -85, 125, 189, -83, -1356, 1759, 605, 814, -9219, 9959, -5818, 14548, -59838, 67629,
    -4, 7, -91, 117, 177, -106, -1428, 1698, 402, 545, -9416, 9916, -7154, 12980, -61289, 66494,
    -5, 6, -97, 111, 163, -127, -1498, 1634, 185, 288, -9585, 9838, -8540, 11455, -62684, 65290,
    -5, 5, -104, 104, 146, -146, -1567, 1567, -45, 45, -9727, 9727, -9975, 9975, -64019, 64019]
RATE = 22050


def tables():
    out = {}
    for n, text in CODES.items():
        words = [int(w, 16) for w in text.split()]
        k = math.isqrt(len(words))
        out[n] = {w: divmod(i, k) for i, w in enumerate(words)}
    for n in range(17, 32):
        if n != 24:
            out[n] = out[16 if n < 24 else 24]
    return out


PAIRS = tables()
FOURS = {int("1" + c, 2): [i >> s & 1 for s in (3, 2, 1, 0)] for i, c in enumerate(QUADS)}
POWER = [i ** (4 / 3) for i in range(8207)]


def window():
    d = [0.0] * 512
    d[::32] = [0, -29, 213, -459, 2037, -5153, 6574, -37489, 75038, 37489, 6574, 5153, 2037, 459, 213, 29]
    for r in range(1, 17):
        row = WINDOW[16 * r - 16:16 * r]
        for k in range(8):
            d[r + 32 * k] = row[2 * k]
            d[r + 32 * (15 - k)] = row[2 * k + 1]
    for i in range(512):
        if i % 32 > 16:
            d[i] = d[512 - i] * (-1) ** (i // 64 + (512 - i) // 64)
    return [v / 65536 for v in d]


D = window()
D = [[D[j + 32 * i] for i in range(16)] for j in range(32)]
MATRIX = [[math.cos((16 + i) * (2 * k + 1) * math.pi / 64) for k in range(32)] for i in range(64)]


def mdct(n):
    return [[math.cos(math.pi / (2 * n) * (2 * i + 1 + n / 2) * (2 * k + 1)) for k in range(n // 2)] for i in range(n)]


SIN36, SIN12 = [math.sin(math.pi / 36 * (i + .5)) for i in range(36)], [math.sin(math.pi / 12 * (i + .5)) for i in range(12)]
WINDOWS = {0: SIN36, 1: SIN36[:18] + [1] * 6 + SIN12[6:] + [0] * 6, 3: [0] * 6 + SIN12[:6] + [1] * 6 + SIN36[18:]}
M36 = {t: [[w * c for c in row] for w, row in zip(ws, mdct(36))] for t, ws in WINDOWS.items()}
M12 = [[w * c for c in row] for w, row in zip(SIN12, mdct(12))]
CI = [-.6, -.535, -.33, -.185, -.095, -.041, -.0142, -.0037]
ALIAS = [(1 / math.sqrt(1 + c * c), c / math.sqrt(1 + c * c)) for c in CI]


class Bits:
    def __init__(self, data):
        self.bits, self.at = bin(int.from_bytes(b"\x01" + data, "big"))[3:], 0

    def get(self, n):
        self.at += n
        return int(self.bits[self.at - n:self.at] or "0", 2) if n else 0

    def code(self, table):
        v, bits, at = 1, self.bits, self.at
        while v not in table:
            v = v * 2 + (bits[at] == "1")
            at += 1
        self.at = at
        return table[v]


def spectrum(side, data):
    """The 576 lines of a frame and how they are cut into blocks, from the 9 bytes after the header and the frame's main data"""
    side.get(9)
    size, big, gain, compress = side.get(12), side.get(9), side.get(8), side.get(9)
    kind = mixed = 0
    boost = [0, 0, 0]
    if side.get(1):
        kind, mixed = side.get(2), side.get(1)
        select = [side.get(5), side.get(5)]
        boost = [side.get(3) for _ in range(3)]
        ends = [36 if kind == 2 else sum(LONG[:8]), 576]
    else:
        select = [side.get(5) for _ in range(3)]
        a, b = side.get(4), side.get(3)
        ends = [sum(LONG[:a + 1]), sum(LONG[:a + b + 2]), 576]
    scale, quads = side.get(1), side.get(1)
    end = data.at + size
    short = kind == 2
    # Scale factors
    row = 0 if not short else 2 if mixed else 1
    if compress < 400:
        a, b = divmod(compress >> 4, 5)
        lengths, counts = (a, b, compress % 16 >> 2, compress % 4), ((6, 5, 5, 5), (9, 9, 9, 9), (6, 9, 9, 9))[row]
    elif compress < 500:
        a, b = divmod(compress - 400 >> 2, 5)
        lengths, counts = (a, b, compress % 4, 0), ((6, 5, 7, 3), (9, 9, 12, 6), (6, 9, 12, 6))[row]
    else:
        a, b = divmod(compress - 500, 3)
        lengths, counts = (a, b, 0, 0), ((11, 10, 0, 0), (18, 18, 0, 0), (15, 18, 0, 0))[row]
    factors = [data.get(n) for n, c in zip(lengths, counts) for _ in range(c)]
    # The step of each line
    steps = []
    if not short or mixed:
        extra = [0] * 11 + [1, 1, 1, 1, 2, 2, 3, 3, 3, 2, 0] if compress >= 500 else [0] * 22
        longs = 6 if short else 22
        for f, e, n in zip(factors[:longs] + [0], extra, LONG[:longs]):
            steps += [2 ** ((gain - 210 - (f + e) * (2 << scale)) / 4)] * n
        factors = factors[longs:]
    if short:
        factors += [0] * 3
        for i, n in enumerate(SHORT[3 if mixed else 0:]):
            for w in range(3):
                steps += [2 ** ((gain - 210 - factors[3 * i + w] * (2 << scale)) / 4 - 2 * boost[w])] * n
    # The lines
    lines = []
    start = 0
    for table, stop in zip(select, ends):
        stop = min(stop, 2 * big)
        if stop <= start:
            continue
        if table == 0:
            lines += [0] * (stop - start)
        else:
            codes, more = PAIRS[table], LINBITS[table]
            for _ in range(start, stop, 2):
                for v in data.code(codes):
                    if v == 15 and more:
                        v += data.get(more)
                    if v:
                        lines.append(-POWER[v] if data.get(1) else POWER[v])
                    else:
                        lines.append(0)
        start = stop
    while data.at < end and len(lines) < 573:
        four = [1 - (data.get(1)) for _ in range(4)] if quads else data.code(FOURS)
        four = [(-1 if data.get(1) else 1) if v else 0 for v in four]
        if data.at > end:
            break
        lines += four
    data.at = end
    lines += [0] * (576 - len(lines))
    lines = list(map(mul, lines, steps))
    if short:                                     # lines of the three blocks next to each other
        at = 36 if mixed else 0
        for n in SHORT[3 if mixed else 0:]:
            a = lines[at:at + 3 * n]
            lines[at:at + 3 * n] = [a[w * n + i] for i in range(n) for w in range(3)]
            at += 3 * n
    return lines, kind, mixed


def decode(clip):
    """Samples (-32768..32767) of a row of frames, 22,050 for a second"""
    rates = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
    out, kept, at = [], b"", 0
    overlap = [[0.0] * 18 for _ in range(32)]
    v = [[0.0] * 64 for _ in range(16)]
    while at + 13 < len(clip) and clip[at] == 0xFF and clip[at + 1] == 0xF3 and rates[clip[at + 2] >> 4]:
        size = 72000 * rates[clip[at + 2] >> 4] // RATE + (clip[at + 2] >> 1 & 1)
        side, main = Bits(clip[at + 4:at + 13]), clip[at + 13:at + size]
        at += size
        begin = side.get(8)
        side.at = 0
        enough = begin <= len(kept)
        data = Bits(kept[len(kept) - begin:] + main if enough else main)
        kept = (kept + main)[-512:]
        lines, kind, mixed = spectrum(side, data) if enough else ([0.0] * 576, 0, 0)
        for band in range(18, 36 if kind == 2 and mixed else 18 if kind == 2 else 576, 18):
            for i, (c, s) in enumerate(ALIAS):
                a, b = lines[band - 1 - i], lines[band + i]
                lines[band - 1 - i], lines[band + i] = a * c - b * s, b * c + a * s
        slots = []
        for band in range(32):
            x = lines[18 * band:18 * band + 18]
            if not any(x):
                y = [0.0] * 36
            elif kind == 2 and not (mixed and band < 2):
                y = [0.0] * 36
                for w in range(3):
                    for i, row in enumerate(M12):
                        y[6 + 6 * w + i] += sum(map(mul, row, x[w::3]))
            else:
                y = [sum(map(mul, row, x)) for row in M36[0 if kind == 2 else kind]]
            now = list(map(float.__add__, map(float, y[:18]), overlap[band]))
            overlap[band] = list(map(float, y[18:]))
            if band & 1:
                now[1::2] = [-s for s in now[1::2]]
            slots.append(now)
        for sub in zip(*slots):
            v = [[sum(map(mul, row, sub)) for row in MATRIX]] + v[:15]
            parts = [v[i][32:] if i & 1 else v[i][:32] for i in range(16)]
            out += [max(-32768.0, min(32767.0, 32768 * sum(map(mul, d, u)))) for d, u in zip(D, zip(*parts))]
    return out


# ---- Streams of the 2002 program: 48,000 Hz, blocks of 32 bytes with 28 samples of 4 bits for each side ----
STREAM_RATE, BLOCK = 48000, 28
FILTERS = [(0, 0), (60, 0), (115, -52), (98, -55)]


def faster(samples):
    """22,050 to 48,000 samples a second, straight lines between them"""
    out, step = [], RATE / STREAM_RATE
    samples = samples + [0.0, 0.0]
    for i in range(int((len(samples) - 2) / step)):
        at = i * step
        k = int(at)
        a = samples[k]
        out.append(a + (samples[k + 1] - a) * (at - k))
    return out


def encode(samples):
    """One channel, the same on both sides"""
    samples = samples + [0.0] * (-len(samples) % BLOCK)
    out = bytearray()
    a = b = 0
    for at in range(0, len(samples), BLOCK):
        x = samples[at:at + BLOCK]
        if a == b == 0 and not any(x):
            out += bytes(32)
            continue
        one, two = [a] + x[:-1], [b, a] + x[:-2]
        tests = [max(abs(s - (f * p + g * q) / 64) for s, p, q in zip(x, one, two)) for f, g in FILTERS]
        filt = min(range(4), key=tests.__getitem__)
        f, g = FILTERS[filt]
        shift = 12
        while shift and tests[filt] > 7.4 * (4096 >> shift):
            shift -= 1
        size = 4096 >> shift
        block = bytearray([filt << 4 | shift] * 4)
        p, q = a, b
        for s in x:
            guess = (f * p + g * q + 32) >> 6
            n = max(-8, min(7, round((s - guess) / size)))
            p, q = max(-32768, min(32767, guess + n * size)), p
            block.append((n & 15) * 17)
        a, b = p, q
        out += block
    return bytes(out)


# ---- Scenes of the 2002 disc that ask for lines the program no longer has ----
STREAMS, SOUNDS = "audio/data/Streams.bin", "audio/data/Sfx.bin"
OLDER = {"cloudtreasure", "frontend", "insidegal", "linklevel", "swapcircle", "Copy of swaphol"}   # folders in the format before
VOLUME = (168, 99)                               # as most streams of speech have
SHELF = "TTH"                                    # a folder of streams that is there


def u32s(data):
    return struct.unpack(f">{len(data) // 4}I", data[:len(data) // 4 * 4])


def u16s(data):
    return struct.unpack(f">{len(data) // 2}H", data[:len(data) // 2 * 2])


def sounds_of(events):
    """(frame, sound) of the events of a curve"""
    frame = i = 0
    while i < len(events):
        kind, delay, value = struct.unpack(">2BH", events[i])
        frame = value if kind == 0 else frame + delay
        if kind in (6, 15):
            yield frame, value & 0xFFF
        i += 2 if kind == 15 else 1 + value if kind == 11 and value < 0x8000 else 1


def scenes(disc):
    """{scene: [(frame, clip)]} of the scenes without a stream that ask for sounds which are clips of MPEG.bin in the old sound list
    and nothing in the program's own list"""
    part = u32s(disc.read("AUDIO.tab"))[0]
    old = [struct.unpack_from(">H", disc.read("AUDIO.bin"), part + 14 * i)[0] for i in range(4096)]
    now = {struct.unpack_from(">H", disc.read(SOUNDS), i)[0] for i in range(0, len(disc.read(SOUNDS)) - 31, 32)}
    streams = {struct.unpack_from(">H", disc.read(STREAMS), i)[0] for i in range(0, len(disc.read(STREAMS)) - 19, 20)}
    out = {}
    for folder in sorted({p.split("/")[0] for p in disc.files if p.endswith("/ANIMCURV.tab")} - OLDER):
        if folder + "/OBJSEQ2C.tab" not in disc.files:
            continue
        tab, data = u32s(disc.read(folder + "/ANIMCURV.tab")), disc.read(folder + "/ANIMCURV.bin")
        first, actors = u16s(disc.read(folder + "/OBJSEQ2C.tab")), u16s(disc.read(folder + "/OBJSEQ.tab"))
        for scene in range(min(len(first), len(actors) - 1)):
            if scene in streams or scene in out:
                continue
            lines = set()
            for curve in range(first[scene], first[scene] + max(0, actors[scene + 1] - actors[scene])):
                if curve >= len(tab) or not tab[curve] >> 31 or tab[curve] == 0xFFFFFFFF:
                    continue
                at = tab[curve] & 0x7FFFFFFF
                magic, _, count = struct.unpack_from(">4s2H", data, at)
                if magic[:3] != b"SEQ":
                    continue
                for frame, sound in sounds_of([data[at + 8 + 4 * i:at + 12 + 4 * i] for i in range(count)]):
                    if 0 < sound <= 4096 and sound not in now and old[sound - 1] >> 15:
                        lines.add((frame, (old[sound - 1] & 0x7FFF) - 1))
            if lines:
                out[scene] = sorted(lines)
    return out


def files(disc, only=None):
    """Streams with the old lines for these scenes, and the list of streams with their numbers"""
    tab, data = u32s(disc.read("MPEG.tab")), disc.read("MPEG.bin")
    clips, out, rows = {}, {}, b""
    for scene, lines in scenes(disc).items():
        if only and scene not in only:
            continue
        track = []
        for frame, clip in lines:
            if clip not in clips:
                clips[clip] = faster(decode(data[tab[clip]:tab[clip + 1]]))
            sound, at = clips[clip], frame * STREAM_RATE // 60
            track += [0.0] * (at + len(sound) - len(track))
            track[at:at + len(sound)] = map(float.__add__, track[at:at + len(sound)], sound)
        track += [0.0] * (STREAM_RATE + -(len(track) + STREAM_RATE) % (1024 * BLOCK))
        name = f"{SHELF}/dp{scene}"
        out[f"streams/{name}.adp"] = encode(track)
        rows += struct.pack(">H2B16s", scene, *VOLUME, name.encode())
    out[STREAMS] = disc.read(STREAMS) + rows
    return out
