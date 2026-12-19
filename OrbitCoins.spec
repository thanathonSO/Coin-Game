from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files

project = Path(SPECPATH)
game_assets = [
    (str(project / name), name) for name in ("images", "sounds", "music", "fonts")
]

analysis = Analysis(
    [str(project / "my_game.py")],
    pathex=[str(project)],
    datas=[*game_assets, *collect_data_files("pgzero", includes=["data/icon.png"])],
)
archive = PYZ(analysis.pure)

executable = EXE(
    archive,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="OrbitCoins",
    console=False,
    upx=False,
)

bundle = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    name="OrbitCoins",
    upx=False,
)
