from PyInstaller.utils.hooks import collect_all, collect_submodules

datas_pydantic_ai, binaries_pydantic_ai, hiddenimports_pydantic_ai = collect_all('pydantic_ai')
datas_genai_prices, binaries_genai_prices, hiddenimports_genai_prices = collect_all('genai_prices')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries_pydantic_ai + binaries_genai_prices,
    datas=[
        ('scrapers', 'scrapers'),
    ] + datas_pydantic_ai + datas_genai_prices,
    hiddenimports=[
        'pydantic',
        'pydantic_ai',
        'pydantic_ai.models.openai',
        'pydantic_ai.providers.ollama',
        'apscheduler',
        'bs4',
        'beautifulsoup4',
        'ddgs',
        'fastapi',
        'uvicorn',
        'rich',
        'requests',
        'httpx',
        'websockets',
        'anyio',
        'logfire',
    ] + hiddenimports_pydantic_ai + hiddenimports_genai_prices,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['logfire', 'pytest', 'tests'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='maritime_news_reporter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
