import random
import json

DEVICE_PROFILES = [
    # --- WINDOWS (NVIDIA / AMD / Intel) ---
    {
        "platform": "Win32",
        "cores": [8, 12, 16],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1", "1920x1080x24@1.25"],
        "webgl": "Google Inc. (NVIDIA)~ANGLE (NVIDIA, NVIDIA GeForce GTX 1070 (0x00001B81) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "5ae0d560",
        "fonts": "b311f4c4",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [12, 16, 24],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1", "3840x2160x24@1.5"],
        "webgl": "Google Inc. (NVIDIA)~ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 (0x00002504) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "8f2a9c11",
        "fonts": "b311f4c4",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [16, 24, 32],
        "mem": [32, 64],
        "screens": ["2560x1440x24@1", "3840x2160x24@1.5", "1920x1080x24@1"],
        "webgl": "Google Inc. (NVIDIA)~ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 (0x00002786) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "4d1e7b03",
        "fonts": "c904a21e",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [6, 8, 12],
        "mem": [16],
        "screens": ["1920x1080x24@1", "1920x1080x24@1.25"],
        "webgl": "Google Inc. (NVIDIA)~ANGLE (NVIDIA, NVIDIA GeForce GTX 1660 SUPER (0x000021C4) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "91c4e822",
        "fonts": "b311f4c4",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [8, 12, 16],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1"],
        "webgl": "Google Inc. (NVIDIA)~ANGLE (NVIDIA, NVIDIA GeForce RTX 2060 (0x00001F08) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "2b7f5a90",
        "fonts": "a812d4f0",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [8, 12],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1"],
        "webgl": "Google Inc. (AMD)~ANGLE (AMD, AMD Radeon RX 6600 (0x000073FF) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "7e3d1c45",
        "fonts": "b311f4c4",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [6, 8, 12],
        "mem": [8, 16],
        "screens": ["1920x1080x24@1", "1366x768x24@1"],
        "webgl": "Google Inc. (AMD)~ANGLE (AMD, AMD Radeon RX 580 2048SP (0x00006FDF) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "6a9b2f18",
        "fonts": "d401e88b",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [12, 16],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1"],
        "webgl": "Google Inc. (AMD)~ANGLE (AMD, AMD Radeon(TM) Graphics (0x00001638) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "1f8c4e77",
        "fonts": "b311f4c4",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [4, 8, 12],
        "mem": [8, 16],
        "screens": ["1920x1080x24@1", "1920x1080x24@1.25", "1366x768x24@1"],
        "webgl": "Google Inc. (Intel)~ANGLE (Intel, Intel(R) UHD Graphics 630 (0x00003E92) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "3c0e9a54",
        "fonts": "e721b90c",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [8, 12],
        "mem": [8, 16],
        "screens": ["1920x1080x24@1.25", "1920x1200x24@1.25", "2560x1600x24@1.5"],
        "webgl": "Google Inc. (Intel)~ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x00009A49) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "c45a1d89",
        "fonts": "b311f4c4",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [4, 8],
        "mem": [8],
        "screens": ["1366x768x24@1", "1920x1080x24@1"],
        "webgl": "Google Inc. (Intel)~ANGLE (Intel, Intel(R) HD Graphics 620 (0x00005916) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "a19d3f62",
        "fonts": "f102c84a",
        "audio": ""
    },
    {
        "platform": "Win32",
        "cores": [16, 20, 24],
        "mem": [32],
        "screens": ["2560x1440x24@1", "1920x1080x24@1"],
        "webgl": "Google Inc. (NVIDIA)~ANGLE (NVIDIA, NVIDIA GeForce RTX 3070 (0x00002484) Direct3D11 vs_5_0 ps_5_0, D3D11)",
        "canvas": "e28b7c10",
        "fonts": "b311f4c4",
        "audio": ""
    },

    # --- MACOS (Apple Silicon / Intel) ---
    {
        "platform": "MacIntel",
        "cores": [8],
        "mem": [8, 16],
        "screens": ["1440x900x24@2", "1680x1050x24@2", "1280x800x24@2"],
        "webgl": "Google Inc. (Apple)~ANGLE (Apple, ANGLE Metal Renderer: Apple M1, Unspecified Version)",
        "canvas": "7b4e19c3",
        "fonts": "4a8f12d9",
        "audio": "c81e728d"
    },
    {
        "platform": "MacIntel",
        "cores": [8, 10],
        "mem": [16, 32],
        "screens": ["1512x982x24@2", "1728x1117x24@2", "1800x1169x24@2"],
        "webgl": "Google Inc. (Apple)~ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version)",
        "canvas": "9d2c8a41",
        "fonts": "4a8f12d9",
        "audio": "c81e728d"
    },
    {
        "platform": "MacIntel",
        "cores": [8],
        "mem": [8, 16, 24],
        "screens": ["1470x956x24@2", "1710x1112x24@2"],
        "webgl": "Google Inc. (Apple)~ANGLE (Apple, ANGLE Metal Renderer: Apple M2, Unspecified Version)",
        "canvas": "3f1a6b78",
        "fonts": "5c9e01b2",
        "audio": "c81e728d"
    },
    {
        "platform": "MacIntel",
        "cores": [8, 11, 12],
        "mem": [16, 18, 36],
        "screens": ["1512x982x24@2", "1728x1117x24@2"],
        "webgl": "Google Inc. (Apple)~ANGLE (Apple, ANGLE Metal Renderer: Apple M3 Pro, Unspecified Version)",
        "canvas": "6e8d4c20",
        "fonts": "4a8f12d9",
        "audio": "c81e728d"
    },
    {
        "platform": "MacIntel",
        "cores": [8, 12],
        "mem": [16],
        "screens": ["1680x1050x24@2", "1792x1120x24@2"],
        "webgl": "Google Inc. (ATI Technologies Inc.)~ANGLE (ATI Technologies Inc., AMD Radeon Pro 5300M OpenGL Engine, OpenGL 4.1)",
        "canvas": "2a7c9f55",
        "fonts": "3b1d8e44",
        "audio": ""
    },

    # --- LINUX (Desktop) ---
    {
        "platform": "Linux x86_64",
        "cores": [8, 12, 16],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1"],
        "webgl": "Mesa/X.org~llvmpipe (LLVM 15.0.7, 256 bits)",
        "canvas": "1c9e4b32",
        "fonts": "8d2f7a11",
        "audio": ""
    },
    {
        "platform": "Linux x86_64",
        "cores": [8, 16],
        "mem": [16, 32],
        "screens": ["1920x1080x24@1", "2560x1440x24@1"],
        "webgl": "NVIDIA Corporation~NVIDIA GeForce RTX 3060/PCIe/SSE2",
        "canvas": "5f3a8d91",
        "fonts": "9e1c4b20",
        "audio": ""
    },

    # --- IPHONE (iOS Safari / Chrome) ---
    {
        "platform": "iPhone",
        "cores": [6],
        "mem": [4],
        "screens": ["390x844x24@3"],  # iPhone 12 / 13 / 14
        "webgl": "Apple Inc.~Apple GPU",
        "canvas": "a4f81c29",
        "fonts": "1e9d4a77",
        "audio": "9f2b1c88"
    },
    {
        "platform": "iPhone",
        "cores": [6],
        "mem": [6],
        "screens": ["393x852x24@3"],  # iPhone 14 Pro / 15 / 15 Pro / 16
        "webgl": "Apple Inc.~Apple GPU",
        "canvas": "b8c20e41",
        "fonts": "1e9d4a77",
        "audio": "9f2b1c88"
    },
    {
        "platform": "iPhone",
        "cores": [6],
        "mem": [6, 8],
        "screens": ["430x932x24@3"],  # iPhone 14 Pro Max / 15 Plus / 15 Pro Max
        "webgl": "Apple Inc.~Apple GPU",
        "canvas": "c1d94f30",
        "fonts": "1e9d4a77",
        "audio": "9f2b1c88"
    },
    {
        "platform": "iPhone",
        "cores": [6],
        "mem": [4],
        "screens": ["414x896x24@2"],  # iPhone 11 / XR
        "webgl": "Apple Inc.~Apple GPU",
        "canvas": "d7e32a15",
        "fonts": "2f8a1c66",
        "audio": "9f2b1c88"
    },
    {
        "platform": "iPhone",
        "cores": [6],
        "mem": [8],
        "screens": ["402x874x24@3", "440x956x24@3"],  # iPhone 16 Pro / 16 Pro Max
        "webgl": "Apple Inc.~Apple GPU",
        "canvas": "e9a15b04",
        "fonts": "1e9d4a77",
        "audio": "9f2b1c88"
    },

    # --- ANDROID (Samsung, Xiaomi, Pixel, Poco и др.) ---
    {
        "platform": "Linux armv81",
        "cores": [8],
        "mem": [8, 12],
        "screens": ["360x800x24@3", "412x915x24@2.625"],  # Samsung Galaxy S22 / S23 / S24
        "webgl": "Qualcomm~Adreno (TM) 740",
        "canvas": "4b9c2e71",
        "fonts": "7c3a9d12",
        "audio": "3a8f1e44"
    },
    {
        "platform": "Linux armv81",
        "cores": [8],
        "mem": [8, 12],
        "screens": ["393x873x24@2.75", "412x915x24@2.625"],  # Xiaomi / Poco (Snapdragon 8 Gen 1/2)
        "webgl": "Qualcomm~Adreno (TM) 730",
        "canvas": "6d1f8a33",
        "fonts": "7c3a9d12",
        "audio": "3a8f1e44"
    },
    {
        "platform": "Linux armv81",
        "cores": [8],
        "mem": [6, 8],
        "screens": ["393x873x24@2.75", "360x800x24@3"],  # Redmi Note / Средний сегмент Snapdragon
        "webgl": "Qualcomm~Adreno (TM) 619",
        "canvas": "8e4a2c90",
        "fonts": "6b2d8e19",
        "audio": "3a8f1e44"
    },
    {
        "platform": "Linux armv81",
        "cores": [8],
        "mem": [8, 12],
        "screens": ["412x915x24@2.625", "360x800x24@3"],  # Samsung Exynos / Mali-G715
        "webgl": "ARM~Mali-G715",
        "canvas": "2f7c9b14",
        "fonts": "7c3a9d12",
        "audio": "5d1e9a22"
    },
    {
        "platform": "Linux armv81",
        "cores": [8],
        "mem": [6, 8],
        "screens": ["360x800x24@2", "393x873x24@2.75"],  # MediaTek Helio / Dimensity
        "webgl": "ARM~Mali-G57 MC2",
        "canvas": "9a3e1d65",
        "fonts": "6b2d8e19",
        "audio": "5d1e9a22"
    },
    {
        "platform": "Linux armv81",
        "cores": [8],
        "mem": [8, 12],
        "screens": ["412x915x24@2.625"],  # Google Pixel 7 / 8
        "webgl": "ARM~Mali-G710",
        "canvas": "1b8d4f27",
        "fonts": "7c3a9d12",
        "audio": "5d1e9a22"
    }
]


def generate_stable_af(device_type: str = "any") -> str:
    if device_type == "desktop":
        pool = [p for p in DEVICE_PROFILES if p["platform"] in ("Win32", "MacIntel", "Linux x86_64")]
    elif device_type == "mobile":
        pool = [p for p in DEVICE_PROFILES if p["platform"] in ("iPhone", "Linux armv81")]
    else:
        pool = DEVICE_PROFILES

    profile = random.choice(pool)

    langs = random.choice([
        "ru-RU,ru,en-US,en",
        "ru-RU,ru",
        "ru,en-US,en"
    ])

    return json.dumps({
        "platform": profile["platform"],
        "cores": random.choice(profile["cores"]),
        "mem": random.choice(profile["mem"]),
        "screen": random.choice(profile["screens"]),
        "tz": "Europe/Moscow",
        "langs": langs,
        "canvas": profile["canvas"],
        "webgl": profile["webgl"],
        "fonts": profile["fonts"],
        "audio": profile["audio"]
    })
