"""Plot the filter's frequency response: theory vs. tones run through the model."""
import matplotlib.pyplot as plt
import numpy as np
from model import N, R, cic_model, pdm_modulate

FS = 1_250_000          # input bits per second
FS_OUT = FS / R         # output samples per second
AMP = 0.5


def theory_db(f):
    x = np.pi * np.asarray(f) / FS
    return 20 * N * np.log10(np.abs(np.sin(R * x) / (R * np.sin(x))) + 1e-12)


def measured_db(f, n_out=2000):
    t = np.arange(R * (n_out + 10)) / FS
    y = np.array(cic_model(pdm_modulate(AMP * np.sin(2 * np.pi * f * t))))[10:]
    y = y / R**N                                   # scale so full input = 1
    k = np.arange(len(y))
    w = np.hanning(len(y))
    tone = np.sum(w * y * np.exp(-2j * np.pi * f / FS_OUT * k)) * 2 / w.sum()
    return 20 * np.log10(abs(tone) / AMP)


f = np.linspace(10, 4 * FS_OUT, 4000)
tones = [500, 1000, 2000, 4000, 6000, 8000, 10000, 12000, 15000, 18000]
points = [measured_db(t) for t in tones]
for t, p in zip(tones, points):
    print(f"{t:6d} Hz  measured {p:6.2f} dB  theory {theory_db(t):6.2f} dB")

plt.figure(figsize=(9, 5))
plt.plot(f / 1000, theory_db(f), label="Theory")
plt.plot(np.array(tones) / 1000, points, "o", label="Python model (matches the Verilog)")
plt.axvline(FS_OUT / 2000, color="gray", ls="--", label="Half the output rate (19.5 kHz)")
plt.ylim(-120, 5)
plt.xlabel("Frequency (kHz)")
plt.ylabel("Gain (dB)")
plt.title("Decimate: 4th-order CIC, divide by 32")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("../docs/frequency_response.png", dpi=150)
print("saved docs/frequency_response.png")
