"""Lê dados/brutos.json (de coletar.py) e grava site/dados.json, já
classificado, para a página do Radar Araguaína.

Uso: python gerar.py
"""
import json, os, re, unicodedata
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))

# Subsídio bruto de vereador na folha de novembro de 2026 do Portal da
# Transparência da Câmara (acessoainformacao.araguaina.to.leg.br/cidadao/transparencia/folhas)
SALARIO = 18128.02
CADEIRAS = 19
POSSE = "2025-01-01"

GRUPOS = ["Pedidos nos bairros", "Perguntas e cobranças", "Homenagens",
          "Propostas de lei", "Outros"]
TEMAS = [
    ("Asfalto, buracos e calçadas", r"CALCADA|NIVELAMENTO|COMPLEMENT\w* ASFALT|ASFALT|PAVIMENT|RECAPE|TAPA.?BURACO|BURACO|MEIO.?FIO|BLOQUETE|CASCALH|PATROLA|TERRAPLAN|ENCASCALH"),
    ("Trânsito e sinalização", r"SINALIZ|FAIXA DE PEDESTRE|FAIXA ELEVADA|QUEBRA.?MOLA|REDUTOR|LOMBADA|SEM[AÁ]FORO|ASTT|TR[AÂ]NSITO|PLACA|ROTAT[OÓ]RIA|ESTACIONAMENTO"),
    ("Limpeza e poda", r"LIMPEZA|RO[CÇ]AGEM|RO[CÇ]ADA|PODA|CAPINA|ENTULHO|LIXO|COLETA|TERRENO BALDIO|MATO"),
    ("Iluminação", r"ILUMINA|L[AÂ]MPADA|LUMIN[AÁ]RIA|POSTE|\bLED\b|ENERGIA"),
    ("Água, esgoto e drenagem", r"[AÁ]GUA|ESGOTO|DRENAGEM|BUEIRO|GALERIA|BOCA DE LOBO|SANEAMENTO|\bBRK\b|ALAGA|EROS[AÃ]O|CANALIZA"),
    ("Praças, esporte e lazer", r"PRA[CÇ]A|ACADEMIA|QUADRA POLI|QUADRA DE|QUADRA ESPORT|CAMPO DE|CAMPO DE FUTEBOL|ESPORT|LAZER|PARQUINHO|PLAYGROUND|PISTA DE CAMINHADA"),
    ("Saúde", r"SA[UÚ]DE|\bUBS\b|\bUPA\b|HOSPITAL|M[EÉ]DIC|AMBUL[AÂ]NCIA|VACIN|ODONTO|FARM[AÁ]CIA|REM[EÉ]DIO|MEDICAMENTO"),
    ("Educação", r"ESCOLA|CRECHE|CMEI|EDUCA|ALUNO|ESTUDANT|PROFESSOR"),
    ("Segurança", r"SEGURAN[CÇ]A|POL[IÍ]CIA|GUARDA|C[AÂ]MERA|VIDEOMONITOR|VIGIL[AÂ]NCIA|VIATURA"),
    ("Transporte", r"[OÔ]NIBUS|TRANSPORTE|PONTO DE [OÔ]NIBUS|ABRIGO|PARADA"),
    ("Moradia e regularização", r"REGULARIZACAO FUNDIARIA|ESCRITURA|TITULACAO|HABITAC|MORADIA|CASA LEGAL"),
]
TEMAS_RE = [(n, re.compile(r)) for n, r in TEMAS]

COBRANCA = re.compile(r"INFORMA[CÇ]|ESCLARECIMENT|C[OÓ]PIA|RELAT[OÓ]RIO|CONVOCA|AUDI[EÊ]NCIA P[UÚ]BLICA|COMPARECIMENTO|FISCALIZ|PRESTA[CÇ][AÃ]O DE CONTAS|EXPLICA")
APELO = re.compile(r"DEPUTAD|SENADOR|GOVERNADOR|GOVERNO DO ESTADO|GOVERNO FEDERAL|SECRETARIA DE ESTADO|SECRET[AÁ]RI[OA] DE ESTADO|MINIST|ENERGISA|DNIT|PRESIDENTE DA REP|ESTADUAL|FEDERAL")
HOMENAGEM = re.compile(r"SESS[AÃ]O SOLENE|T[IÍ]TULO DE CIDAD|HONRA AO M[EÉ]RITO|HOMENAG|COMENDA|MEDALHA|APLAUSO|CONGRATULA|PESAR|LOUVOR|RECONHECIMENTO|VOTOS DE")
OUTROS_MOCAO = re.compile(r"REP[UÚ]DIO|APOIO|PROTESTO|SOLIDARIEDADE")
DENOMINA = re.compile(r"DENOMIN|D[AÁ] NOME|INSTITUI O DIA|INSTITUI A SEMANA|INSTITUI O M[EÊ]S|CALEND[AÁ]RIO OFICIAL|DATA COMEMORATIVA|INCLUI NO CALEND")
INTERNO = re.compile(r"PRESIDENTE DESTA CASA|PRESIDENTE DA CAMARA|PLENARIO|SESSAO SIMULADA|SESSAO ITINERANTE|LICENCA|MANDATO|URGENCIA|TRIBUNA|INCLUSAO EM PAUTA|RETIRADA|ADIAMENTO|DESARQUIV|PRORROGACAO DE PRAZO")
UTILIDADE = re.compile(r"UTILIDADE P[UÚ]BLICA")

LEI = {"PL", "PLC", "PELO", "PR", "PDL"}
EMENDAS = {"EM", "EA", "ESUP", "ESUB", "ELOA"}

PEQUENAS = {"DE", "DA", "DO", "DOS", "DAS", "E"}
ROMANOS = {"I", "II", "III", "IV", "V", "VI"}
PARA = r"(?=,|\.|;|:|\(|\)| - | – | EM ARAGU| ARAGUA[IÍ]NA ?[-–/]| NESTA| NESTE| DESTA| DESTE| NO MUNIC| PR[OÓ]XIMO| ENTRE | ESQUINA| COM A | COM O | COM RUA| QUADRA| QD| LOTE| N[º°] | NA RUA| NA AV| NO SETOR| NO BAIRRO| VISANDO| PARA | ONDE | QUE | A FIM| AFIM| CONFORME| BEM COMO| E NA | E NO | EM NOSSA CIDADE| DE NOSSA CIDADE| NO CENTRO| NA CIDADE| MUNIC[IÍ]PIO DE| DE ARAGUA[IÍ]NA| EM FRENTE| NO CRUZAMENTO| CRUZAMENTO| NA LATERAL| DO LADO| AO LADO| COM AVENIDA| COM AV| LOCALIZAD| EM AMBOS| ENTE A| EQUINA| FRENTE AO| FRENTE A | NA DIVISA| DIVISA| AO SETOR| AO BAIRRO| E A | E À | NAS PROXIMIDADES| NO DIA| NO DISTRITO| NO PER[IÍ]METRO| NO TRECHO| INTERLIGANDO| IN[IÍ]CIO|$)"
BAIRRO_RE = re.compile(r"\b(SETOR|BAIRRO|JARDIM|VILA|LOTEAMENTO|RESIDENCIAL|CONJUNTO|POVOADO|DISTRITO|CHÁCARAS?)\s+(.{2,45}?)" + PARA)
RUA_RE = re.compile(r"\b(RUA|AVENIDA|AV\.|ALAMEDA|TRAVESSA|RODOVIA|ESTRADA|VIELA)\s+(?:NA RUA\s+)?(.{1,45}?)" + PARA[:-1] + r"| SETOR | BAIRRO )")


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def titulo(s):
    out = []
    for i, w in enumerate(s.split()):
        if w in ROMANOS or re.fullmatch(r"\d+[A-Z]?", w):
            out.append(w)
        elif len(w) <= 3 and not re.search(r"[AEIOUÁÉÍÓÚÂÊÔÃÕ]", w):
            out.append(w)
        elif i and w in PEQUENAS:
            out.append(w.lower())
        else:
            out.append(w[:1] + w[1:].lower())
    return " ".join(out)


def limpa_nome(tipo, nome):
    nome = re.sub(r"\s+", " ", nome).strip(" .,-–\"'")
    nome = re.sub(r"^(DE|DO|DA|DENOMINAD[OA])\s+", "", nome)
    nome = re.sub(r"(\s+(DE|DO|DA|DOS|DAS|E|NO|NA))+$", "", nome)
    # "Tocantins Centro", "Senador Centro": o bairro é o primeiro nome
    if tipo in ("SETOR", "BAIRRO") and " " in nome:
        nome = re.sub(r" CENTRO$", "", nome)
    if re.match(r"(E|NA|NO|EM|AO) ", nome):
        return None
    if not nome or len(nome) < 2 or re.fullmatch(r"[\d ]+", nome) and tipo in ("SETOR", "BAIRRO"):
        return None
    if nome in {"PÚBLICO", "PUBLICO", "MUNICIPAL", "INDUSTRIAL", "ESQUINA"}:
        return None
    prefixo = {"BAIRRO": ""}.get(tipo, tipo + " ")
    return titulo(prefixo + nome)


def acha_bairro(txt):
    m = BAIRRO_RE.search(txt)
    return limpa_nome(m.group(1), m.group(2)) if m else None


def acha_rua(txt):
    m = RUA_RE.search(txt)
    if not m:
        return None
    tipo = {"AV.": "AVENIDA"}.get(m.group(1), m.group(1))
    nome = re.sub(r"\s+", " ", m.group(2)).strip(" .,-–\"'")
    nome = re.sub(r"(\s+(DE|DO|DA|DOS|DAS|E|NO|NA))+$", "", nome)
    nome = re.sub(r"^(RUA|AVENIDA|ALAMEDA|TRAVESSA)\s+", "", nome) if tipo == "RUA" and re.match(r"(ALAMEDA|TRAVESSA|AVENIDA)\s", nome) else nome
    if re.match(r"(ALAMEDA|TRAVESSA|AVENIDA)\s", m.group(2)) and tipo == "RUA":
        tipo = m.group(2).split()[0]
    if len(nome) < 1 or re.match(r"(LOCALIZAD|NA |NO |EM |E )", nome) or nome in ("NA", "NO", "EM", "E"):
        return None
    return titulo(tipo + " " + nome)


def tema(txt):
    for i, (_, rx) in enumerate(TEMAS_RE):
        if rx.search(txt):
            return i
    return -1


def grupo(sigla, txt):
    if sigla in ("REQ", "IND"):
        if INTERNO.search(txt) and not HOMENAGEM.search(txt):
            return 4
        if HOMENAGEM.search(txt):
            return 2
        if COBRANCA.search(txt) or (sigla == "IND" and APELO.search(txt)):
            return 1
        return 0
    if sigla == "MOC":
        return 4 if OUTROS_MOCAO.search(txt) and not HOMENAGEM.search(txt) else 2
    if sigla in LEI:
        if DENOMINA.search(txt) or (sigla == "PDL" and HOMENAGEM.search(txt + " " + "")) or re.search(r"T[IÍ]TULO|CIDAD[AÃ]O", txt) and sigla == "PDL":
            return 2
        if UTILIDADE.search(txt):
            return 4
        return 3
    if sigla in EMENDAS:
        return 4
    return None  # atas, autógrafos, vetos etc. não entram


def main():
    with open(os.path.join(AQUI, "dados", "brutos.json"), encoding="utf-8") as f:
        bruto = json.load(f)

    pessoas = {}
    for p in bruto["proponentes"]:
        nome = re.sub(r"\s+", " ", p["nome"]).strip()
        if nome.lower().startswith("ver."):
            pessoas[p["ID"]] = {"id": p["ID"], "nome": nome[4:].strip(), "partido": p.get("partido") or "",
                                "foto": f"fotos/{p['ID']}.jpg" if os.path.exists(os.path.join(AQUI, "site", "fotos", f"{p['ID']}.jpg")) else "",
                                "situacao": p.get("situacao") or ""}

    itens, usados = [], Counter()
    for p in bruto["proposicoes"]:
        autores = [a["ID"] for a in p["proponente"] if a["ID"] in pessoas]
        if not autores:
            continue
        txt = re.sub(r"\s+", " ", p["ementa"].replace(" ", " ")).strip()
        up = txt.upper()
        sa = sem_acento(up)
        g = grupo(p["sigla_especie"], sa)
        if g is None:
            continue
        b = acha_bairro(up)
        r = acha_rua(up) if g == 0 else None
        t = tema(sa) if g in (0, 1) else -1
        itens.append([p["ID"], p["sigla_especie"], p["numero"], p["ano"], txt, g, t, b or "", r or "", autores])
        usados.update(autores)

    # Junta grafias do mesmo lugar (acento, "Setor"/"Bairro" na frente).
    def chave(n):
        n = sem_acento(n).lower()
        if n.startswith(("rua ", "avenida ", "alameda ", "travessa ", "rodovia ", "estrada ", "viela ")):
            return n
        n = re.sub(r"^((setor|bairro|loteamento|residencial)\s+)+", "", n)
        return {"centro": "central"}.get(n, n)
    for col in (7, 8):
        formas = defaultdict(Counter)
        for it in itens:
            if it[col]:
                formas[chave(it[col])][it[col]] += 1
        melhor = {k: c.most_common(1)[0][0] for k, c in formas.items()}
        for it in itens:
            if it[col]:
                it[col] = melhor[chave(it[col])]

    itens.sort(key=lambda x: x[0], reverse=True)
    vereadores = [v for k, v in pessoas.items() if usados[k]]

    # O problema que não some: mesmo pedido (rua + bairro + tema) várias vezes.
    rep = defaultdict(list)
    for it in itens:
        if it[5] == 0 and it[8] and it[6] >= 0:
            rep[(sem_acento(it[8]).lower(), sem_acento(it[7]).lower(), it[6])].append(it)
    repetidos = []
    for (_, _, t), lst in rep.items():
        if len(lst) >= 3:
            repetidos.append({"rua": lst[0][8], "bairro": lst[0][7], "tema": t, "ids": [x[0] for x in lst],
                              "anos": sorted({x[3] for x in lst}), "autores": len({a for x in lst for a in x[9]})})
    repetidos.sort(key=lambda r: (-len(r["ids"]), r["rua"]))

    os.makedirs(os.path.join(AQUI, "site"), exist_ok=True)
    saida = {"coletado_em": bruto["coletado_em"], "salario": SALARIO, "cadeiras": CADEIRAS, "posse": POSSE,
             "grupos": GRUPOS, "temas": [n for n, _ in TEMAS], "vereadores": vereadores,
             "itens": itens, "repetidos": repetidos}
    with open(os.path.join(AQUI, "site", "dados.json"), "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, separators=(",", ":"))

    print("itens", len(itens), "vereadores", len(vereadores), "repetidos", len(repetidos))
    print("grupos", Counter(GRUPOS[i[5]] for i in itens).most_common())
    print("temas", Counter(TEMAS[i[6]][0] if i[6] >= 0 else "-" for i in itens if i[5] == 0).most_common())
    print("bairros", Counter(i[7] for i in itens if i[7]).most_common(40))
    print("ruas", Counter(i[8] for i in itens if i[8]).most_common(25))
    print("sem bairro (pedidos)", sum(1 for i in itens if i[5] == 0 and not i[7]))
    for r in repetidos[:12]:
        print(len(r["ids"]), r["rua"], "|", r["bairro"], "|", TEMAS[r["tema"]][0], r["anos"], r["autores"])


if __name__ == "__main__":
    main()
