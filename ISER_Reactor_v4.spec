# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['iser_bundled.py'],
    pathex=[],
    binaries=[],
    datas=[('frontend/assets', 'frontend/assets'), ('frontend/reactor 2.obj', 'frontend'), ('backend', 'backend'), ('frontend', 'frontend')],
    hiddenimports=['numpy', 'scipy', 'trimesh', 'pyqtgraph', 'pyqtgraph.opengl', 'OpenGL', 'OpenGL.GL', 'OpenGL.GLU', 'OpenGL.GLUT'],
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
    name='ISER_Reactor_v4',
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
    icon=['frontend\\assets\\logo.png'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ISER_Reactor_v4',
)
