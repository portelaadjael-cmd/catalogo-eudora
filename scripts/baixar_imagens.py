"""Baixa imagens oficiais confirmadas por SKU, sem substituir arquivos existentes."""
import json, pathlib, urllib.request, time
manifest=json.loads(pathlib.Path("imagens/fontes.json").read_text(encoding="utf-8"))
out=pathlib.Path("imagens");out.mkdir(exist_ok=True)
ok=[];fail=[]
for sku,url in manifest.items():
    dest=out / f"{sku}.jpg"
    if dest.exists() and dest.stat().st_size>1000:
        ok.append(sku);continue
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"image/avif,image/webp,image/jpeg,image/*;q=0.8,*/*;q=0.5"})
        with urllib.request.urlopen(req,timeout=25) as resp:
            data=resp.read(8_000_000)
            ct=resp.headers.get("Content-Type","")
        if not data.startswith(b"\xff\xd8\xff"):
            raise ValueError(f"Formato inesperado: {ct}, assinatura={data[:12]!r}")
        if len(data)<3000:
            raise ValueError("Imagem muito pequena")
        dest.write_bytes(data);ok.append(sku)
    except Exception as e:
        fail.append(f"{sku}: {e}")
    time.sleep(1)
print("Imagens locais:",ok)
print("Pendentes:",fail)
