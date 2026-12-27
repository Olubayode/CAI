import numpy as np
import pytest
from cai.geometry import signed_projected_angle, relative_rotation
from cai.events import upward_crossings

def test_angle():
    assert signed_projected_angle([1,0],[0,1]) == 90
    assert signed_projected_angle([1,0],[0,-1]) == -90

def test_degenerate():
    with pytest.raises(ValueError): signed_projected_angle([0,0],[1,0])

def test_rotation():
    r=np.array([[0,-1,0],[1,0,0],[0,0,1]])
    np.testing.assert_allclose(relative_rotation(r,r),np.eye(3))
    np.testing.assert_allclose(relative_rotation(np.eye(3),r),r)
    with pytest.raises(ValueError): relative_rotation(np.diag([-1,1,1]),r)

def test_force():
    assert upward_crossings([0,1,2,3,4],[0,19,20,0,21]).tolist()==[2,4]
    with pytest.raises(ValueError): upward_crossings([1,1],[0,21])
