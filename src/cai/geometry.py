import numpy as np

def signed_projected_angle(a, b):
    """Degrees in caller-defined Cartesian 2D frame; not anatomical inversion."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != (2,) or b.shape != (2,) or not np.isfinite([a,b]).all() or min(np.linalg.norm(a),np.linalg.norm(b)) < 1e-12:
        raise ValueError("Invalid projected vectors")
    return float(np.degrees(np.arctan2(a[0]*b[1]-a[1]*b[0], a@b)))

def relative_rotation(shank, foot):
    """Relative rotation of proper bases expressed in the same frame."""
    s,f = np.asarray(shank,float),np.asarray(foot,float)
    for r in (s,f):
        if r.shape != (3,3) or not np.isfinite(r).all() or not np.allclose(r.T@r,np.eye(3),atol=1e-6) or not np.isclose(np.linalg.det(r),1,atol=1e-6):
            raise ValueError("Invalid rotation basis")
    return s.T@f
