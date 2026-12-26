import numpy as np
import matplotlib.pyplot as plt
import skrf as rf
from skrf.vectorFitting import VectorFitting

ntwk = rf.Network('./palace_model/QCEC_sg13g2_diff_ports_data/output/QCEC_sg13g2_diff_ports/QCEC_sg13g2_diff_ports.s3p')
ntwk.name = 'QCEC_tank'

# 1. Load & fit
vf = VectorFitting(ntwk)
vf.vector_fit(n_poles_real=1, n_poles_cmplx=2, fit_proportional=False)

# 2. Export subcircuit
out_cir = 'QCEC_tank.cir'
vf.write_spice_subcircuit_s(out_cir, create_reference_pins=True)
print(f"Exported SPICE subcircuit to: {out_cir}")
print(f"Max RMS error: {vf.get_rms_error():.5f} | skrf is_passive(): {vf.is_passive()}\n")

# 2a. Impedance-Scaling Fix because ngspice clamps resistors below 1e-12 Ω
# In each state network, multiplying Rp by 10^{9} while dividing Cx, Gx, and Fx by 10^{9}
# leaves the state voltage v_x(t) and all pole frequencies unchanged, while moving Rp into the safe range
import re

SCALE = 1e9
out = []
with open('QCEC_tank.cir') as f:
    for line in f:
        tokens = line.split()
        if tokens and tokens[0].startswith(('Cx', 'Gx', 'Fx')):
            tokens[-1] = f"{float(tokens[-1]) / SCALE:.15g}"
            line = ' '.join(tokens) + '\n'
        elif tokens and tokens[0].startswith('Rp'):
            tokens[-1] = f"{float(tokens[-1]) * SCALE:.15g}"
            line = ' '.join(tokens) + '\n'
        out.append(line)

with open('QCEC_tank.cir', 'w') as f:
    f.writelines(out)
print("Rescaled QCEC_tank.cir state networks by 1e9.")


# 3. Inspect poles, residues, and constant matrix D
print("=== Poles (rad/s and equivalent GHz) ===")
for i, p in enumerate(vf.poles):
    print(f"  p[{i}] = {p.real:+.4e} {p.imag:+.4e}j  (|p|/2pi = {abs(p)/(2*np.pi)/1e9:.2f} GHz)")

print(f"\nResidues shape (n_responses x n_poles): {vf.residues.shape}")
print("Constant matrix D (n_responses):", np.round(vf.constant_coeff, 4))

# 4. Check passivity from DC to 200 GHz (max singular value of S must be <= 1.0)
f_check = np.linspace(0, 200e9, 2001)
s_fit_wide = vf.get_model_response(0, 0, f_check)  # quick check
S_wide = np.zeros((len(f_check), 3, 3), dtype=complex)
for i in range(3):
    for j in range(3):
        S_wide[:, i, j] = vf.get_model_response(i, j, f_check)
max_sv = np.linalg.svd(S_wide, compute_uv=False)[:, 0]
print(f"\nPassivity check (0–200 GHz): max singular value = {max_sv.max():.6f} "
      f"at {f_check[np.argmax(max_sv)]/1e9:.2f} GHz")

# 5. Plot fitted response vs EM data + passivity
f_ghz = ntwk.f / 1e9
fig, axes = plt.subplots(2, 2, figsize=(12, 8))

# S11, S22, S33 magnitude (dB)
ax = axes[0, 0]
for p, col in zip([0, 1, 2], ['C0', 'C1', 'C2']):
    s_em = ntwk.s[:, p, p]
    s_vf = vf.get_model_response(p, p, ntwk.f)
    ax.plot(f_ghz, 20*np.log10(np.abs(s_em)), col, label=f'S{p+1}{p+1} EM')
    ax.plot(f_ghz, 20*np.log10(np.abs(s_vf)), col+'--', label=f'S{p+1}{p+1} VF')
ax.set_title('Reflection Magnitude (dB)')
ax.set_xlabel('Frequency (GHz)')
ax.set_ylabel('Magnitude (dB)')
ax.legend(ncol=2, fontsize=8)
ax.grid(True)

# S21, S31, S32 magnitude (dB)
ax = axes[0, 1]
for (i, j), col in zip([(1, 0), (2, 0), (2, 1)], ['C0', 'C1', 'C2']):
    s_em = ntwk.s[:, i, j]
    s_vf = vf.get_model_response(i, j, ntwk.f)
    ax.plot(f_ghz, 20*np.log10(np.abs(s_em)), col, label=f'S{i+1}{j+1} EM')
    ax.plot(f_ghz, 20*np.log10(np.abs(s_vf)), col+'--', label=f'S{i+1}{j+1} VF')
ax.set_title('Transmission Magnitude (dB)')
ax.set_xlabel('Frequency (GHz)')
ax.set_ylabel('Magnitude (dB)')
ax.legend(ncol=2, fontsize=8)
ax.grid(True)

# S11, S21 phase (deg)
ax = axes[1, 0]
for (i, j), col in zip([(0, 0), (1, 0)], ['C0', 'C1']):
    s_em = np.angle(ntwk.s[:, i, j], deg=True)
    s_vf = np.angle(vf.get_model_response(i, j, ntwk.f), deg=True)
    ax.plot(f_ghz, s_em, col, label=f'S{i+1}{j+1} EM')
    ax.plot(f_ghz, s_vf, col+'--', label=f'S{i+1}{j+1} VF')
ax.set_title('Phase (deg)')
ax.set_xlabel('Frequency (GHz)')
ax.set_ylabel('Phase (deg)')
ax.legend(fontsize=8)
ax.grid(True)

# Passivity singular values 0–200 GHz
ax = axes[1, 1]
ax.plot(f_check/1e9, max_sv, 'C3', label=r'$\sigma_{\max}(S)$')
ax.axhline(1.0, color='k', linestyle=':', label='Passivity limit (1.0)')
ax.set_title('Passivity Check (0–200 GHz)')
ax.set_xlabel('Frequency (GHz)')
ax.set_ylabel(r'Max Singular Value $\sigma_{\max}$')
ax.legend(fontsize=8)
ax.grid(True)

plt.tight_layout()
plt.savefig('qcec_vf_check.png', dpi=150)
print("Saved plot to: qcec_vf_check.png")
