"""Copy the built site into the Android app with the fonts bundled, so the app works offline.
Run after build/site.py. Fonts: Inter and Noto Sans Devanagari (SIL Open Font License), from @fontsource."""
import re, shutil, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = pathlib.Path('/tmp/fnt/x')
OUT = ROOT / 'android/app/src/main/assets/www'
STORE = ROOT / 'build/fonts'   # kept copy so a fresh container needs no download

def main():
    STORE.mkdir(parents=True, exist_ok=True)
    want = []
    for w in (400, 500, 600, 700, 800):
        want.append(('Inter', w, f'fontsource-inter-5.3.2/package/files/inter-latin-{w}-normal.woff2', 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'))
        want.append(('Inter', w, f'fontsource-inter-5.3.2/package/files/inter-latin-ext-{w}-normal.woff2', 'U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF'))
    for w in (400, 500, 600, 700):
        want.append(('Noto Sans Devanagari', w, f'fontsource-noto-sans-devanagari-5.3.2/package/files/noto-sans-devanagari-devanagari-{w}-normal.woff2', 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+20F0,U+25CC,U+A830-A839,U+A8E0-A8FF,U+11B00-11B09'))
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'fonts').mkdir(parents=True)
    faces = []
    for fam, w, rel, rng in want:
        name = pathlib.Path(rel).name
        src = FONTS / rel
        if src.exists(): shutil.copy(src, STORE / name)
        shutil.copy(STORE / name, OUT / 'fonts' / name)
        faces.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{name}) format('woff2');unicode-range:{rng}}}")
    html = (ROOT / 'site/index.html').read_text(encoding='utf-8')
    n0 = len(html)
    html = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', html)
    html, k = re.subn(r'<link href="https://fonts\.googleapis\.com[^>]*>', '<style>' + ''.join(faces) + '</style>', html)
    assert k == 1, 'font link not found'
    assert 'fonts.googleapis' not in html and 'fonts.gstatic' not in html
    (OUT / 'index.html').write_text(html, encoding='utf-8')
    print(f'app assets: index.html {len(html)//1024} KB (site {n0//1024} KB), {len(faces)} font files')

if __name__ == '__main__':
    main()
