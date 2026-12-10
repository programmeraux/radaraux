"""Baixa da API pública da Câmara de Araguaína (n2gov) os vereadores e as
proposições do mandato atual (desde 2025) e grava dados/brutos.json.

Uso: python coletar.py
"""
import json, os, subprocess, time, urllib.parse

API = "https://api_araguaina.n2gov.com.br"
ANOS = [2025, 2026]
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados")


def get(caminho, **params):
    url = f"{API}/{caminho}?" + urllib.parse.urlencode(params, doseq=True)
    # Usa o curl: o host tem "_" no nome e o urllib do Python recusa o
    # certificado curinga por isso; o curl o valida normalmente.
    for tentativa in range(4):
        try:
            r = subprocess.run(["curl", "-sSf", "-m", "60", "-A", "radar-araguaina/1.0", url],
                               capture_output=True, check=True)
            return json.loads(r.stdout.decode("utf-8"))
        except Exception:  # noqa: BLE001
            if tentativa == 3:
                raise
            time.sleep(2 + tentativa * 3)


def main():
    os.makedirs(PASTA, exist_ok=True)
    proponentes = get("proponentes", all="true")
    proposicoes = []
    for ano in ANOS:
        offset, lote = 0, 100
        while True:
            pag = get("proposicoes", limit=lote, offset=offset, order_by="default",
                      docadm="N", norma="N", ano=ano)
            if not pag:
                break
            proposicoes += [p for p in pag if p.get("ano") == ano]
            print(f"{ano}: {offset + len(pag)} lidas", flush=True)
            if len(pag) < lote:
                break
            offset += lote
    vistos, unicas = set(), []
    for p in proposicoes:
        if p["ID"] not in vistos:
            vistos.add(p["ID"]); unicas.append(p)
    with open(os.path.join(PASTA, "brutos.json"), "w", encoding="utf-8") as f:
        json.dump({"coletado_em": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "proponentes": proponentes, "proposicoes": unicas}, f, ensure_ascii=False)
    print(f"Total: {len(unicas)} proposições")


if __name__ == "__main__":
    main()
