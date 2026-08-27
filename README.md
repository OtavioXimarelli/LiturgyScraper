# LiturgyScraper

Serviço Python que coleta periodicamente a **Liturgia Diária** da **CNBB / Igreja em Oração** (fonte primária), valida contra o **Vatican News — Palavra do Dia** (fonte secundária) e envia um batch JSON para o backend principal (Java/Spring Boot + PostgreSQL).

> Documentação completa das decisões: [`Welcome to Markdown.md`](./Welcome%20to%20Markdown.md)

## Stack

- Python 3.14
- `httpx` — cliente HTTP
- `BeautifulSoup4` + `lxml` — parsing HTML
- `Pydantic` — validação de modelos/contrato
- `tenacity` — retry/backoff
- `pytest` — testes
- Docker + cron no VPS (execução semanal, stateless)

## Estrutura

```text
app/
├── sources/       # acesso às fontes (cnbb.py, vatican.py)
├── parsers/       # parsing do HTML (cnbb_parser.py, vatican_parser.py)
├── models/        # modelos Pydantic do contrato
├── validators/    # validação estrutural e cruzada entre fontes
├── services/      # orquestração do scraping
└── main.py        # entrypoint

tests/
├── fixtures/      # HTMLs reais salvos (cnbb/, vatican/)
├── test_cnbb_parser.py
└── test_vatican_parser.py

deploy/crontab.example   # cron semanal (domingo 03:00)
Dockerfile               # imagem para rodar no VPS
docker-compose.yml       # docker compose run --rm scraper
```

## Desenvolvimento

```bash
uv sync --all-groups          # instalar dependências (.venv)
uv run pytest                 # rodar testes
uv run python -m app.main     # executar o scraper
```

## Execução em produção (VPS)

```bash
cp .env.example .env          # configurar URL/token do Spring Boot
docker compose build
docker compose run --rm scraper
```

Agendado via cron (ver `deploy/crontab.example`):

```cron
0 3 * * 0 docker compose run --rm scraper
```

## Regras-chave

- Janela de coleta: ~14 dias à frente.
- CNBB = `PRIMARY`; Vatican News = `VALIDATION`.
- Dois hashes SHA-256 por dia: `sourceHash` (HTML bruto) e `contentHash` (JSON canônico normalizado).
- Envio em **um único batch** via `POST /internal/v1/liturgy/import` (idempotente, upsert no lado Java).
- Python **não acessa o PostgreSQL** nem conhece IDs internos do banco.

## Próximo passo

Investigar a estrutura real do HTML da CNBB e do Vatican News (dias comum, domingo, memória, festa, solenidade, leituras alternativas) antes de implementar os parsers, e fechar o schema definitivo.
