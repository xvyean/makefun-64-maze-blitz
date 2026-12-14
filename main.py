"""64-Maze Blitz: bit-parallel BFS with sparse fallback. Python 3."""
import os
import sys

BITS = bytes.maketrans(b".SE#", b"1110")


def shortest(rows, width):
    # One zero bit between rows prevents horizontal wraparound.
    board = b"#".join(rows)
    shift = width + 1
    start = len(board) - 1 - board.index(b"S")
    end = len(board) - 1 - board.index(b"E")
    free = int(board.translate(BITS), 2)
    front = 1 << start
    target = 1 << end
    free ^= front
    distance = 0
    while front:
        # Long winding corridors can require thousands of thin layers.
        if distance == 320:
            return sparse(front, free, shift, end, distance)
        front = ((front << 1) | (front >> 1) |
                 (front << shift) | (front >> shift)) & free
        distance += 1
        if front & target:
            return distance
        free ^= front
    return -1


def sparse(front, free, stride, end, distance):
    # Reverse orientation is already encoded in the bit indices.
    cells = bytearray(format(free, "b"), "ascii")[::-1]
    cells.extend(b"0" * (stride + 1))  # Also guards negative indices.
    layer = []
    while front:
        bit = front & -front
        layer.append(bit.bit_length() - 1)
        front ^= bit
    while layer:
        distance += 1
        following = []
        for p in layer:
            for q in (p - 1, p + 1, p - stride, p + stride):
                if 0 <= q < len(cells) and cells[q] == 49:
                    if q == end:
                        return distance
                    cells[q] = 48
                    following.append(q)
        layer = following
    return -1


def solve(data):
    tokens = iter(data.split())
    answers = []
    for _ in range(int(next(tokens))):
        r, c = int(next(tokens)), int(next(tokens))
        answers.append(str(shortest([next(tokens) for _ in range(r)], c)))
    return "\n".join(answers) + "\n"


def main(source="/input", dest="/output"):
    names = [n for n in os.listdir(source) if n.endswith(".in")] if os.path.isdir(source) else []
    if not names:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    os.makedirs(dest, exist_ok=True)
    for name in names:
        with open(os.path.join(source, name), "rb") as inp:
            result = solve(inp.read())
        with open(os.path.join(dest, name[:-3] + ".out"), "w") as out:
            out.write(result)


if __name__ == "__main__":
    main()
