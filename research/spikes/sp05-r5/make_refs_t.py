"""SP02 spike: ngspice reference pipeline matching SpiceForge's LinearOversampler.
Input: deterministic test signal at 48 kHz (82.41 Hz fundamental plus 2nd to 5th harmonics, 1/k amplitudes,
scaled to a 0.5 V peak for 0.125 s then 1.0 V peak for 0.125 s). ngspice is driven by a PWL source through the
input samples (the same linear interpolation LinearOversampler applies), its node voltage is sampled at the
engine's step times (n-1+(j+1)/F)/fs and averaged per output sample, as LinearOversampler.Downsample does.
Also runs an own-code BDF2+Newton model of each circuit at F=8 to show the size of discretisation error."""
import numpy as np, math, subprocess, sys, json
FS, F, DUR = 48000, 8, 0.25
n = int(FS*DUR); t = np.arange(n)/FS
sig = sum(math.pi**0*np.sin(2*np.pi*82.41*k*t)/k for k in range(1,6)); sig /= np.max(np.abs(sig))
x = np.where(t < DUR/2, 0.5, 1.0)*sig
np.savetxt('input_48k.txt', x, fmt='%.17g')
CIRCUITS = {
 'clipper': ("R1 in a 100\nD1 a b DM\nD2 b a DM\nR2 b 0 100\n.model DM D (IS=1p N=1)\n", 'a'),
 'rc2':     ("R1 in n1 100\nC1 n1 0 10u\nR2 n1 out 100\nC2 out 0 10u\n", 'out'),
}
def ngspice(name, body, node):
    pts = ' '.join(f'{k/FS:.12g} {v:.17g}' for k, v in enumerate(x))
    deck = f"* SP02 {name}\nV1 in 0 PWL({pts})\n{body}" \
           ".options temp=21.0255 tnom=21.0255 method=trap reltol=1e-8 abstol=1e-15 vntol=1e-11 gmin=1e-18\n" \
           f".tran {1/(FS*F*4):.12g} {DUR:.12g} 0 {1/(FS*F*4):.12g}\n.control\nrun\nwrdata {name}_raw.txt v({node})\nquit\n.endc\n.end\n"
    open(f'{name}.cir','w').write(deck)
    r = subprocess.run(['ngspice','-b',f'{name}.cir'], capture_output=True, text=True)
    if r.returncode != 0: sys.exit(f'ngspice failed for {name}: {r.stderr[-500:]}')
    d = np.loadtxt(f'{name}_raw.txt')
    ts = np.array([(k-1+(j+1)/F)/FS for k in range(n) for j in range(F)])
    v = np.interp(ts, d[:,0], d[:,1]).reshape(n, F).mean(axis=1)
    v[0] = np.nan  # sample 0's steps lie before t=0
    return v
def bdf2(name, Fx):
    """Own-code model with LiveSPICE-like numerics: BDF2 (BE first step), Newton to 1e-14, linear input interpolation."""
    h = 1/(FS*Fx); IS, VT = 1e-12, 25.35e-3
    xs = np.empty(n*Fx); prev = 0.0
    for k in range(n):
        for j in range(Fx): xs[k*Fx+j] = prev + (x[k]-prev)*(j+1)/Fx
        prev = x[k]
    out = np.empty(n*Fx)
    if name == 'clipper':   # memoryless: (vin - va)/100 = 2 IS sinh((va-vb)/VT) = vb/100, symmetric so va-vb = d
        d = 0.0
        for s, vin in enumerate(xs):
            for _ in range(60):
                f = (vin - d)/200 - 2*IS*math.sinh(d/VT)   # R1+R2 in series with the diode pair
                df = -1/200 - 2*IS*math.cosh(d/VT)/VT
                dd = f/df; d -= dd
                if abs(dd) < 1e-15: break
            i = (vin - d)/200; out[s] = vin - 100*i
        return out.reshape(n, Fx).mean(axis=1)
    R, C = 100.0, 10e-6
    A = np.array([[-2/(R*C), 1/(R*C)], [1/(R*C), -1/(R*C)]]); B = np.array([1/(R*C), 0.0])
    I = np.eye(2); y1 = np.zeros(2); y2 = np.zeros(2)
    for s, vin in enumerate(xs):
        if s == 0: y = np.linalg.solve(I - h*A, y1 + h*B*vin)
        else: y = np.linalg.solve(1.5*I - h*A, 2*y1 - 0.5*y2 + h*B*vin)
        y2, y1 = y1, y; out[s] = y[1]
    return out.reshape(n, Fx).mean(axis=1)
res = {}
for name, (body, node) in CIRCUITS.items():
    ref = ngspice(name, body, node); np.savetxt(f'{name}_ref_48k.txt', ref, fmt='%.17g')
    m = np.arange(n) >= 480   # skip the first 10 ms
    for Fx in (4, 8, 16):
        y = bdf2(name, Fx)
        e = 20*math.log10(np.sqrt(np.mean((y[m]-ref[m])**2))/np.sqrt(np.mean(ref[m]**2)))
        res[f'{name}_F{Fx}'] = round(e, 2); print(f'{name:8s} F={Fx:2d}: rms error vs ngspice {e:7.2f} dB')
json.dump(res, open('errors.json','w'), indent=1)
