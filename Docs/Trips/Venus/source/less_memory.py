"""Cycles takes a double portion of memory on a new Mac when it thinks that there is room for it: 2.7 GB instead of 1.35. It looks at how
much this program has reserved already. So this reserves some, without ever using it: that costs no real memory."""
import ctypes

GB = 1 << 30
PORTION = 2.7 * GB     # The double one
HEADROOM = 2.25 * GB   # It only doubles when at least this much is left after that. On this Mac: 1/8 of 18 GB
_kept = []


def reserve(scene=.8 * GB):
    """Call it before the first picture. The scene is what Cycles needs for the shapes and pictures: "Mem:" at "Updating Integrator". Too
    much is also wrong: when less than nothing is left, it miscounts and doubles after all. So this ends up in the middle."""
    metal = ctypes.CDLL("/System/Library/Frameworks/Metal.framework/Metal")
    objc = ctypes.CDLL("/usr/lib/libobjc.dylib")
    metal.MTLCreateSystemDefaultDevice.restype = ctypes.c_void_p
    objc.sel_registerName.restype, objc.sel_registerName.argtypes = ctypes.c_void_p, [ctypes.c_char_p]
    device = metal.MTLCreateSystemDefaultDevice()

    def call(name, *args, result=ctypes.c_uint64, kinds=()):
        send = ctypes.cast(objc.objc_msgSend, ctypes.CFUNCTYPE(result, ctypes.c_void_p, ctypes.c_void_p, *kinds))
        return send(device, objc.sel_registerName(name), *args)
    room = call(b"recommendedMaxWorkingSetSize")
    size = int(room - PORTION - HEADROOM / 2 - scene - call(b"currentAllocatedSize"))
    for _ in range(4):
        made = call(b"newBufferWithLength:options:", max(0, size) // 4, 0, result=ctypes.c_void_p, kinds=(ctypes.c_uint64, ctypes.c_uint64))
        if made:
            _kept.append(made)
    print(f"reserved {len(_kept)} pieces: Metal counts {call(b'currentAllocatedSize') / GB:.2f} GB, room for {room / GB:.1f} GB", flush=True)
