"""SP01 spike: BDF2 + Newton diode clipper at fs*8 (LiveSPICE-like numerics, own code) vs ngspice converged reference.
Prints the error of the BDF2 render relative to ngspice, in dB, at several oversampling factors."""
import numpy as np, math, sys
ref = np.loadtxt('clipper_t_out.txt'); tr, vr = ref[:,0], ref[:,1]
IS, N, VT, R, C = 2.52e-9, 1.752, 25.35e-3, 2.2e3, 10e-9
def i_d(v): return 2*IS*math.sinh(v/(N*VT))
def g_d(v): return 2*IS*math.cosh(v/(N*VT))/(N*VT)
def run(fs):
    h = 1/fs; n = int(round(5e-3*fs)); v = np.zeros(n+1); t = np.arange(n+1)*h
    for k in range(1, n+1):
        vin = math.sin(2*math.pi*1000*t[k])
        if k == 1:   # backward Euler start: C (v-v0)/h
            a, b = C/h, -C/h*v[0]
        else:        # BDF2: C (3v - 4v1 + v2)/(2h)
            a, b = 1.5*C/h, C/h*(-2*v[k-1] + 0.5*v[k-2])
        x = v[k-1]
        for _ in range(50):
            f = a*x + b + i_d(x) + (x - vin)/R
            df = a + g_d(x) + 1/R
            dx = f/df; x -= dx
            if abs(dx) < 1e-13: break
        v[k] = x
    return t, v
for over in (1, 2, 4, 8, 16):
    fs = 48000*over; t, v = run(fs)
    vi = np.interp(t, tr, vr); m = t > 1e-3
    err = 20*math.log10(np.sqrt(np.mean((v[m]-vi[m])**2))/np.sqrt(np.mean(vi[m]**2)))
    print(f"oversample {over:2d}x  fs={fs:7d}  rms error vs ngspice = {err:7.1f} dB")
