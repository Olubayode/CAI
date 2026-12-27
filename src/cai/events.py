import numpy as np

def upward_crossings(time_ns, force_n, threshold_n=20.0):
    """Sample-level candidate crossings only; no filtering or gait state rules."""
    t,f=np.asarray(time_ns),np.asarray(force_n,float)
    if t.ndim!=1 or f.shape!=t.shape or not np.issubdtype(t.dtype,np.integer) or not np.isfinite(f).all() or np.any(np.diff(t)<=0) or not np.isfinite(threshold_n) or threshold_n<=0:
        raise ValueError("Invalid force stream")
    return t[1:][(f[:-1]<threshold_n)&(f[1:]>=threshold_n)]
