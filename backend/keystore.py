"""Encrypts the API key with Windows Data Protection (DPAPI).

Only the same Windows user on the same computer can decrypt the value, so a copied
.env file does not reveal the key. It does not protect against other programs
running as that user.
"""

import base64
import ctypes
import os
from ctypes import wintypes


class KeyStoreError(Exception):
    pass


class _Blob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_char))]


def _run(function_name, data):
    if os.name != "nt":
        raise KeyStoreError("Key encryption needs Windows. Use the GEMINI_API_KEY variable.")
    buffer = ctypes.create_string_buffer(data, len(data))
    source = _Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))
    result = _Blob()
    function = getattr(ctypes.WinDLL("crypt32", use_last_error=True), function_name)
    # The five middle arguments are unused; flag 1 forbids pop-up prompts.
    if not function(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(result)):
        raise KeyStoreError(
            "Windows could not process the key. A key encrypted by another user "
            "or computer cannot be read here."
        )
    try:
        return ctypes.string_at(result.data, result.size)
    finally:
        kernel = ctypes.WinDLL("kernel32")
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree(ctypes.cast(result.data, ctypes.c_void_p))


def encrypt(text):
    return base64.b64encode(_run("CryptProtectData", text.encode("utf-8"))).decode("ascii")


def decrypt(value):
    try:
        raw = base64.b64decode(value, validate=True)
    except ValueError as error:
        raise KeyStoreError("The encrypted key is damaged.") from error
    return _run("CryptUnprotectData", raw).decode("utf-8")
