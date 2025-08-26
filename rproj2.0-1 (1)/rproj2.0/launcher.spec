# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[('libopus-0.dll', '.')],
    datas=[('tool.enc', '.'), ('keys_encrypted.key', '.'), ('private.pem', '.')],
    hiddenimports=['winsdk.windows.devices.geolocation', 'Crypto.Util.Padding', 'os', 'io', 'cv2', 'winsdk', 'discord', 'uuid', 'threading', 'pyautogui', 'psutil', 'win32api', 'win32event', 'discord.ext.tasks', 'binascii', 'pathlib', 'discord.ext.commands', 'pynput.keyboard', 'pynput.mouse', 'asyncio', 'numpy', 'shutil', 'winshell', 'mimetypes', 'mss', 'cv2', 'cryptography.fernet', 'imageio', 'base64', 'win32gui', 'win32crypt', 'datetime', 'subprocess', 'sounddevice', 'wave', 'PIL.Image', 'PIL.ImageDraw', 'ctypes', 'aiohttp', 'tkinter', 'json', 'ssl', 'certifi', 'Crypto.Cipher.AES', 'Crypto.Protocol.KDF', 'Crypto.Random', 'sqlite3', 'requests', 'vlc', 'sys', 'platform', 're', 'zipfile', 'pynacl', 'pyaudio', 'comtypes', 'pycaw.pycaw'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='launcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)