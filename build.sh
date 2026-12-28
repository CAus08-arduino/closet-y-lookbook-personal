#!/usr/bin/env bash
# Junta src/ en un solo archivo: index.html
set -eo pipefail
cd "$(dirname "$0")"; mkdir -p tmp; python3 src/arma.py
npx tailwindcss -i src/src.css -o tmp/out.css 2>&1 | { grep -iE 'error|warn' || true; }
python3 - <<'P'
import base64,glob,os
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
s=open('tmp/src.html').read()
f="@font-face{font-family:'Mona Sans Variable';font-weight:200 900;font-stretch:75% 125%;font-display:swap;src:url(data:font/woff2;base64,"+b('node_modules/@fontsource-variable/mona-sans/files/mona-sans-latin-wdth-normal.woff2')+") format('woff2')}\n"
s=s.replace('/*CSS*/',f+open('tmp/out.css').read())
s=s.replace('/*FOTOS*/','\n'+',\n'.join(f"  {os.path.basename(p)[:-5]}: 'data:image/webp;base64,{b(p)}'" for p in sorted(glob.glob('src/prendas/*.webp')))+'\n')
G=lambda d:'\n'+',\n'.join(f"  {os.path.basename(p)[:-5]}: 'data:image/webp;base64,{b(p)}'" for p in sorted(glob.glob(d+'/*.webp')))+'\n'
s=s.replace('/*ESCENAS*/',G('src/escenas'))
open('index.html','w').write(s);print(len(s))
P
