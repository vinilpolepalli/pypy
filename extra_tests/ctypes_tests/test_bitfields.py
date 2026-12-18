import sys
import pytest
from ctypes import *


def test_set_fields_attr():
    class A(Structure):
        pass
    A._fields_ = [("a", c_byte), ("b", c_ubyte)]

def test_set_fields_attr_bitfields():
    class A(Structure):
        pass
    A._fields_ = [("a", POINTER(A)), ("b", c_ubyte, 4)]

def test_set_fields_cycle_fails():
    class A(Structure):
        pass
    with pytest.raises(AttributeError):
        A._fields_ = [("a", A)]


def test_bytes_of_structure_with_bitfields():
    class S(Structure):
        _fields_ = [("a", c_uint8, 4), ("b", c_uint8, 4)]

    s = S(a=1, b=15)
    data = bytes(s)
    assert len(data) == 1
    t = S.from_buffer_copy(data)
    assert (t.a, t.b) == (1, 15)
    if sys.byteorder == "little":
        assert data == b"\xf1"
    p = "<" if sys.byteorder == "little" else ">"
    assert memoryview(s).format == "T{%sB:a:%sB:b:}" % (p, p)
    assert memoryview(s).itemsize == 1


class PickledBits(Structure):
    _fields_ = [("a", c_uint8, 4), ("b", c_uint8, 4)]


def test_pickle_structure_with_bitfields():
    import pickle
    s2 = pickle.loads(pickle.dumps(PickledBits(a=1, b=15)))
    assert (s2.a, s2.b) == (1, 15)
