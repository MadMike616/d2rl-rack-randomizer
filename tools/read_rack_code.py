"""Read the two rack routines from a manually launched local D2RLoader."""

import argparse
import ctypes as ct
from ctypes import wintypes as win
from pathlib import Path
import struct
import sys


# Entry and call-site bytes verified by the Drop Logger on build 95032.
RACKS = (
    ("armor", 0x58F560, 0x58F5AF, 0x43F4F0),
    ("weapon", 0x58F5F0, 0x58F63F, 0x4414C0),
)
RACK_ENTRY = bytes.fromhex("40 53 48 83 EC 30 48 8B D9 48 8B 49 08")
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
CODE_BYTES = 0x600


def bind(dll, name, result, *parameters):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = parameters
    return function


def capture(pid, loader_path):
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    psapi = ct.WinDLL("psapi", use_last_error=True)
    open_process = bind(kernel, "OpenProcess", win.HANDLE, win.DWORD, win.BOOL, win.DWORD)
    close_handle = bind(kernel, "CloseHandle", win.BOOL, win.HANDLE)
    query_path = bind(kernel, "QueryFullProcessImageNameW", win.BOOL,
                      win.HANDLE, win.DWORD, win.LPWSTR, ct.POINTER(win.DWORD))
    enum_modules = bind(psapi, "EnumProcessModules", win.BOOL,
                        win.HANDLE, ct.POINTER(win.HMODULE), win.DWORD, ct.POINTER(win.DWORD))
    read_memory = bind(kernel, "ReadProcessMemory", win.BOOL, win.HANDLE,
                       ct.c_void_p, ct.c_void_p, ct.c_size_t, ct.POINTER(ct.c_size_t))

    process = open_process(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
    if not process:
        raise ct.WinError(ct.get_last_error())

    try:
        path = ct.create_unicode_buffer(32768)
        path_size = win.DWORD(len(path))
        if not query_path(process, 0, path, ct.byref(path_size)):
            raise ct.WinError(ct.get_last_error())
        if Path(path.value).resolve() != loader_path:
            raise ValueError("PID belongs to a different executable.")

        # The first module is the process image and supplies the runtime base.
        base = win.HMODULE()
        needed = win.DWORD()
        if not enum_modules(process, ct.byref(base), ct.sizeof(base), ct.byref(needed)):
            raise ct.WinError(ct.get_last_error())
        if not base.value or needed.value < ct.sizeof(base):
            raise ValueError("The loader's main image was unavailable.")

        def read(rva, length):
            data = ct.create_string_buffer(length)
            copied = ct.c_size_t()
            if not read_memory(process, base.value + rva, data, length, ct.byref(copied)):
                raise ct.WinError(ct.get_last_error())
            if copied.value != length:
                raise ValueError(f"Incomplete read at RVA 0x{rva:X}.")
            return data.raw

        for name, handler, call, callee in RACKS:
            opcode = read(call, 5)
            expected = b"\xe8" + struct.pack("<i", callee - (call + 5))
            if read(handler, len(RACK_ENTRY)) != RACK_ENTRY or opcode != expected:
                raise ValueError(f"{name.capitalize()} rack witnesses did not match.")

        return [(name, callee, read(callee, CODE_BYTES)) for name, _, _, callee in RACKS]
    finally:
        close_handle(process)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", type=int)
    args = parser.parse_args()
    loader = (Path(__file__).resolve().parents[3] / "D2RLoader.exe").resolve()
    try:
        for name, rva, code in capture(args.pid, loader):
            print(f"{name} RVA 0x{rva:X}, {len(code)} bytes")
            for offset in range(0, len(code), 16):
                print(f"{rva + offset:08X}  {code[offset:offset + 16].hex(' ')}")
    except (OSError, ValueError) as error:
        print(f"Rack capture failed. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
