# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

import customtkinter
from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules


datas = []
binaries = []
hiddenimports = []
app_icon = Path("assets/app_icon.ico")
app_icon_png = Path("assets/app_icon.png")

for package_name in ("customtkinter", "reportlab", "docx"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package_name)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

datas += collect_data_files("customtkinter", includes=["assets/**/*"])
customtkinter_assets = Path(customtkinter.__file__).resolve().parent / "assets"
datas.append((str(customtkinter_assets), "customtkinter/assets"))
for asset_file in customtkinter_assets.rglob("*"):
    if asset_file.is_file():
        relative_parent = asset_file.relative_to(customtkinter_assets).parent
        datas.append(
            (
                str(asset_file),
                str(Path("customtkinter/assets") / relative_parent),
            )
        )

hiddenimports += collect_submodules("PIL")

datas.append((str(app_icon), "assets"))
datas.append((str(app_icon_png), "assets"))


a = Analysis(
    ["app.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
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
    [],
    exclude_binaries=True,
    name="DentalArchive",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(app_icon),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="DentalArchive",
)
