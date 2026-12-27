"""Golden model: the same filter in plain Python, checked against the Verilog."""
N, R, BW = 4, 32, 22


def wrap(v):
    """Keep 22 bits, signed, just like the hardware registers."""
    v &= (1 << BW) - 1
    return v - (1 << BW) if v >> (BW - 1) else v


def pdm_modulate(signal):
    """Turn values from -1 to 1 into a stream of 0/1 bits, like the mic does."""
    acc, prev, bits = 0.0, -1, []
    for s in signal:
        acc += s - prev
        prev = 1 if acc >= 0 else -1
        bits.append(1 if prev == 1 else 0)
    return bits


def cic_model(bits):
    """Run the filter one clock at a time and return its output samples."""
    i, d, cnt, out = [0] * N, [0] * N, 0, []
    for b in bits:
        if cnt == R - 1:                 # combs, every 32nd clock
            c = i[3]
            for k in range(N):
                c, d[k] = wrap(c - d[k]), c
            out.append(c)
        x = 1 if b else -1               # integrators, every clock
        i = [wrap(i[0] + x), wrap(i[1] + i[0]), wrap(i[2] + i[1]), wrap(i[3] + i[2])]
        cnt = (cnt + 1) % R
    return out
