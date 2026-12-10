# R5 check: effect of SpiceForge-like Newton stopping rule (rel 1e-4, abs 1e-6, cap 8, extrapolated guess with restart after 3,
# pnjlim-style critical 30) on the floating diode clipper at 8x LinearOversampler, vs a fully converged solve.
import numpy as np, math, sys
x = np.loadtxt(sys.argv[1]); FS=48000; F=8; n=len(x)
IS, VT = 1e-12, 25.35e-3
xs = np.empty(n*F); prev = 0.0
for k in range(n):
    d = (x[k]-prev)/F
    for j in range(F):
        prev += d; xs[k*F+j] = prev
def f(d, vin): return (vin-d)/200 - 2*IS*math.sinh(d/VT)
def df(d): return -1/200 - 2*IS*math.cosh(d/VT)/VT
def solve(cap, rel, ab, extrap=True, limit=True):
    out=np.empty(len(xs)); hist=[0.0,0.0]; capped=0; its=[]
    for s,vin in enumerate(xs):
        dprev=hist[0]
        d = 2*hist[0]-hist[1] if extrap else hist[0]
        cur_d=d; cur_a=vin-100*(vin-d)/200
        it=0; spent=0; restarted=not extrap
        while True:
            it+=1
            nd = d - f(d,vin)/df(d)
            lim=False
            if limit:
                b=d/VT; a_=nd/VT
                if not (abs(a_)<=30 or abs(a_-b)<=2):
                    # symmetric approx of pnjlim on |x|
                    sgn=1 if a_>0 else -1; bb=abs(b); aa=abs(a_)
                    if bb>0:
                        q=1+(aa-bb); lx = bb+math.log(q) if q>0 else 30
                    else: lx=math.log(aa)
                    nd=sgn*lx*VT; lim=True
            na = vin-100*(vin-nd)/200
            done = abs(nd-cur_d) < abs(cur_d)*rel+ab and abs(na-cur_a) < abs(cur_a)*rel+ab and not lim
            cur_d, cur_a, d = nd, na, nd
            if done: break
            if it==cap: capped+=1; break
            if extrap and not restarted and it==3:
                restarted=True; spent=it; it=0; d=hist[0]; cur_d=hist[0]; cur_a=vin-100*(vin-d)/200
        hist=[d,hist[0]]; out[s]=cur_a; its.append(it+spent)
    return out.reshape(n,F).mean(axis=1), capped, np.mean(its)
ref,_,_ = solve(200, 0, 1e-15, extrap=False, limit=False)
m = np.arange(n)>=480
for cap in (8,32):
    y,c,mi = solve(cap,1e-4,1e-6)
    e=20*math.log10(np.sqrt(np.mean((y[m]-ref[m])**2))/np.sqrt(np.mean(ref[m]**2)))
    print(f"cap {cap}: rms error vs converged {e:.1f} dB, capped steps {c}, mean iterations {mi:.2f}")
