# Radar Araguaína

O que cada vereador de Araguaína-TO propôs desde a posse, em 2025, contado a partir dos dados públicos da Câmara Municipal.

- Propostas: sistema público de processos da Câmara (araguaina.n2gov.com.br).
- Salário: folha de pagamento no Portal da Transparência da Câmara.
- Mapa: © colaboradores do OpenStreetMap.

Os dados são atualizados todo dia, automaticamente. Bairro, rua e assunto saem do texto oficial de cada proposta por regra automática e podem ter erro: cada proposta tem o link da página oficial para conferir.

## Como funciona

- `coletar.py` baixa as propostas da API pública da Câmara.
- `gerar.py` classifica e grava `site/dados.json`.
- `.github/workflows/atualizar.yml` roda os dois todo dia e publica a pasta `site` no GitHub Pages.
