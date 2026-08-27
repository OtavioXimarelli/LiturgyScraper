Claro. Abaixo está um `.md` consolidando as decisões, arquitetura e próximos passos desta conversa, para você poder colar/salvar e continuar em outra sessão sem perder o contexto.

# Projeto — Scraper de Liturgia Diária CNBB/Vaticano

## 1. Objetivo

Construir um serviço responsável por coletar periodicamente a **Liturgia Diária**, principalmente da **CNBB**, com validação secundária através do **Vatican News**, normalizar os dados e enviá-los para o backend principal da aplicação.

O backend principal será desenvolvido em:

* Java
* Spring Boot
* PostgreSQL

O scraper será desenvolvido separadamente em:

* Python
* HTTP client (`httpx` inicialmente)
* BeautifulSoup/lxml para parsing
* Pydantic para validação dos modelos
* pytest para testes
* Docker

O scraper ficará rodando em um **VPS**.

---

# 2. Arquitetura definida

A arquitetura desejada é:

```text
                         ┌─────────────────────┐
                         │        CNBB         │
                         │ Igreja em Oração    │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │ CNBB Scraper        │
                         │ Python              │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │ Normalizer          │
                         │ + Validator         │
                         └──────────┬──────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
           ┌────────────────┐             ┌─────────────────┐
           │ Vatican News   │             │ Cross Validator │
           │ Scraper        │────────────▶│                 │
           └────────────────┘             └────────┬────────┘
                                                   │
                                                   ▼
                                      ┌────────────────────────┐
                                      │ Java / Spring Boot     │
                                      │ LiturgiaImportService  │
                                      └───────────┬────────────┘
                                                  │
                                                  ▼
                                           ┌────────────┐
                                           │ PostgreSQL │
                                           └────────────┘
```

### Responsabilidade do Python

O Python será responsável por:

1. Acessar as fontes.
2. Extrair o conteúdo.
3. Fazer parsing.
4. Normalizar os dados.
5. Validar a estrutura.
6. Comparar fontes.
7. Calcular hashes.
8. Enviar um batch para o Spring Boot.

### Responsabilidade do Spring Boot

O Java será responsável por:

1. Receber o batch.
2. Validar o contrato.
3. Aplicar regras de domínio.
4. Fazer upsert.
5. Gerenciar IDs.
6. Persistir no PostgreSQL.
7. Manter histórico/versionamento.
8. Expor a API pública da aplicação.

O Python **não deve conhecer IDs internos do banco do Java**.

---

# 3. Fontes

## Fonte primária

### CNBB / Igreja em Oração

Site:

[https://liturgiadiaria.edicoescnbb.com.br/](https://liturgiadiaria.edicoescnbb.com.br/)

A CNBB aponta o Igreja em Oração como plataforma de Liturgia Diária.

A plataforma disponibiliza informações como:

* data;
* celebração;
* tempo litúrgico;
* cor litúrgica;
* leituras;
* referências bíblicas;
* textos;
* salmo;
* evangelho;
* antífonas;
* orações;
* outros elementos litúrgicos.

A CNBB informa que a plataforma utiliza a tradução oficial dos textos litúrgicos no Brasil.

## Fonte secundária

### Vatican News — Palavra do Dia

Estrutura de URL observada:

```text
https://www.vaticannews.va/pt/palavra-do-dia/YYYY/MM/DD.html
```

Exemplo:

```text
https://www.vaticannews.va/pt/palavra-do-dia/2026/08/21.html
```

O Vatican News será usado principalmente para:

* conferência;
* validação;
* detecção de divergências;
* aumento da confiabilidade.

Não necessariamente será a fonte primária dos dados.

---

# 4. Estratégia de execução

O scraper será executado **semanalmente** em um VPS.

Inicialmente foi discutido executar aos domingos de madrugada.

Exemplo:

```text
Domingo 03:00
      ↓
Scraper inicia
      ↓
Busca próximos 14 dias
      ↓
CNBB + Vatican News
      ↓
Normalização
      ↓
Validação
      ↓
Batch JSON
      ↓
POST para Spring Boot
      ↓
Upsert no PostgreSQL
```

## Por que 14 dias?

Embora o requisito original seja coletar a semana completa, decidiu-se que buscar aproximadamente **14 dias** traz mais segurança.

Benefícios:

* tolerância a falhas;
* possibilidade de consulta antecipada;
* correções posteriores;
* menor dependência de uma única execução;
* custo computacional praticamente irrelevante.

O Spring pode decidir quais registros realmente precisam ser atualizados.

---

# 5. Scheduler

Não é necessário manter um loop Python permanente.

Preferência:

```text
cron
  ↓
docker compose run --rm scraper
  ↓
executa
  ↓
termina
```

Exemplo conceitual:

```cron
0 3 * * 0 docker compose run --rm scraper
```

O scraper deve ser **stateless**.

Se o processo morrer, basta executar novamente.

---

# 6. Primeira implementação do scraper

Começar sem Playwright.

Stack inicial:

```text
Python
├── httpx
├── BeautifulSoup4 / lxml
├── Pydantic
├── pytest
├── tenacity
└── Docker
```

Fluxo:

```text
HTTP GET
   ↓
HTML
   ↓
BeautifulSoup/lxml
   ↓
Parser
   ↓
Normalizer
   ↓
Pydantic
   ↓
Validator
```

Só utilizar Playwright/Chromium se a investigação demonstrar que algum conteúdo necessário depende de JavaScript.

---

# 7. Estrutura sugerida do projeto Python

```text
liturgia-scraper/
│
├── app/
│   ├── sources/
│   │   ├── cnbb.py
│   │   └── vatican.py
│   │
│   ├── parsers/
│   │   ├── cnbb_parser.py
│   │   └── vatican_parser.py
│   │
│   ├── models/
│   │   └── liturgy.py
│   │
│   ├── validators/
│   │   └── liturgy_validator.py
│   │
│   ├── services/
│   │   └── scraper_service.py
│   │
│   └── main.py
│
├── tests/
│   ├── fixtures/
│   └── test_cnbb_parser.py
│
├── Dockerfile
├── pyproject.toml
└── README.md
```

---

# 8. Testes do scraper

É importante salvar HTMLs reais das fontes como fixtures de teste.

Exemplo:

```text
tests/
└── fixtures/
    ├── cnbb/
    │   ├── normal_day.html
    │   ├── sunday.html
    │   └── solemnity.html
    │
    └── vatican/
        ├── normal_day.html
        └── sunday.html
```

Objetivo:

Se a CNBB alterar o HTML:

```text
site mudou
   ↓
parser quebra
   ↓
pytest detecta
   ↓
corrigir parser
   ↓
reprocessar
```

Isso evita que uma alteração visual do site gere silenciosamente dados incorretos.

---

# 9. Modelo conceitual da liturgia

Não usar uma estrutura rígida como:

```json
{
  "firstReading": {},
  "secondReading": {},
  "psalm": {},
  "gospel": {}
}
```

Porque a liturgia possui variações.

Existem dias com:

```text
Primeira leitura
Salmo
Evangelho
```

dias com:

```text
Primeira leitura
Salmo
Segunda leitura
Evangelho
```

e casos com leituras alternativas:

```text
Jo 11,19-27 ou Lc 10,38-42
```

Portanto, usar:

```json
"readings": []
```

é mais flexível.

---

# 10. Modelo de leitura

Estrutura conceitual:

```json
{
  "type": "GOSPEL",
  "reference": "Mt 22,34-40",
  "title": "Proclamação do Evangelho de Jesus Cristo segundo Mateus",
  "text": "..."
}
```

Para leituras alternativas:

```json
{
  "type": "GOSPEL",
  "options": [
    {
      "reference": "Mt 11,28-30",
      "text": "..."
    },
    {
      "reference": "Mt 25,14-30",
      "text": "..."
    }
  ]
}
```

A referência deve ficar separada do texto.

Isso permitirá futuramente:

* buscas por passagem;
* filtros;
* indexação;
* comparação entre fontes;
* análise das leituras.

---

# 11. Tipos possíveis

Enum inicial:

```text
FIRST_READING
SECOND_READING
PSALM
GOSPEL
ACCLAMATION
SEQUENCE
```

Outros elementos litúrgicos não devem necessariamente ser tratados como `reading`.

---

# 12. Partes litúrgicas

A estrutura poderá evoluir para algo como:

```json
{
  "parts": {
    "entranceAntiphon": {},
    "openingPrayer": {},
    "readings": [],
    "offertoryAntiphon": {},
    "prayerOverOfferings": {},
    "communionAntiphon": {},
    "prayerAfterCommunion": {},
    "concludingRite": {}
  }
}
```

Isso permite ampliar o scraper posteriormente sem alterar toda a arquitetura.

---

# 13. Contrato Python → Spring Boot

A proposta de contrato inicial:

```json
{
  "schemaVersion": "1.0",
  "scraperVersion": "1.0.0",

  "scrapedAt": "2026-08-23T03:15:42Z",

  "period": {
    "from": "2026-08-24",
    "to": "2026-09-06"
  },

  "days": [
    {
      "date": "2026-08-24",

      "celebration": {
        "name": "São Bartolomeu, Apóstolo",
        "type": "FEAST",
        "liturgicalColor": "RED"
      },

      "liturgicalSeason": {
        "name": "Tempo Comum",
        "week": 21
      },

      "parts": {
        "readings": [
          {
            "type": "FIRST_READING",
            "reference": "Ap 21,9b-14",
            "title": "Leitura do Livro do Apocalipse",
            "text": "..."
          },
          {
            "type": "PSALM",
            "reference": "Sl 144(145)",
            "response": "...",
            "text": "..."
          },
          {
            "type": "GOSPEL",
            "reference": "Jo 1,45-51",
            "title": "Proclamação do Evangelho...",
            "text": "..."
          }
        ]
      },

      "sources": [
        {
          "name": "CNBB",
          "role": "PRIMARY",
          "url": "https://...",
          "collectedAt": "2026-08-23T03:15:20Z",
          "sourceHash": "sha256:...",
          "contentHash": "sha256:..."
        },
        {
          "name": "VATICAN_NEWS",
          "role": "VALIDATION",
          "url": "https://...",
          "collectedAt": "2026-08-23T03:15:30Z",
          "sourceHash": "sha256:...",
          "contentHash": "sha256:..."
        }
      ],

      "validation": {
        "status": "VALID",
        "sourcesCompared": 2,
        "warnings": []
      }
    }
  ]
}
```

---

# 14. Hashes

Foi decidido utilizar **SHA-256**.

É recomendado manter dois hashes diferentes.

## 14.1 sourceHash

Hash do conteúdo bruto obtido da fonte.

Fluxo:

```text
HTML bruto
   ↓
SHA-256
   ↓
sourceHash
```

Exemplo:

```text
sourceHash = sha256:abc123...
```

Serve para:

* auditoria;
* debugging;
* identificar mudanças no HTML;
* saber se a resposta da fonte mudou.

## 14.2 contentHash

Hash do conteúdo litúrgico normalizado.

Fluxo:

```text
HTML
 ↓
Parser
 ↓
Normalizer
 ↓
JSON canônico
 ↓
SHA-256
 ↓
contentHash
```

Esse é o hash importante para saber se a **liturgia efetivamente mudou**.

---

# 15. Por que não usar somente hash do HTML?

Porque alterações estruturais no HTML podem não significar alteração do conteúdo.

Exemplo:

```html
<div class="reading">
    <p>Leitura...</p>
</div>
```

pode virar:

```html
<section class="reading">
    <div>
        <p>Leitura...</p>
    </div>
</section>
```

O HTML muda, portanto o SHA-256 do HTML muda.

Mas o conteúdo litúrgico é o mesmo.

Por isso:

```text
sourceHash
```

e

```text
contentHash
```

têm finalidades diferentes.

---

# 16. JSON canônico

Para gerar o `contentHash`, o Python deve criar uma representação determinística.

Exemplo:

```python
import hashlib
import json


def calculate_hash(data: dict) -> str:
    canonical = json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )

    digest = hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest()

    return f"sha256:{digest}"
```

O conteúdo utilizado para o `contentHash` deve conter apenas dados litúrgicos relevantes.

Não incluir:

* `scrapedAt`;
* URL;
* headers HTTP;
* versão do scraper;
* informações temporais da execução.

Caso contrário o hash mudaria a cada execução.

---

# 17. Idempotência

O scraper deve poder executar várias vezes sem criar duplicações.

Exemplo:

```text
24/08/2026
contentHash = AAA
```

Executa novamente:

```text
24/08/2026
contentHash = AAA
```

Resultado:

```text
UNCHANGED
```

Se a fonte corrigir o conteúdo:

```text
24/08/2026
contentHash = BBB
```

Resultado:

```text
UPDATED
```

O Spring deve fazer `upsert` e não simples `insert`.

---

# 18. Histórico

É desejável manter histórico das versões da liturgia.

Exemplo:

```text
Liturgy Day
│
├── Version 1
│   ├── scrapedAt: 23/08
│   └── contentHash: AAA
│
└── Version 2
    ├── scrapedAt: 25/08
    └── contentHash: BBB
```

Isso permite saber quando uma fonte corrigiu uma informação.

Estrutura conceitual:

```text
liturgy_day
    id
    date
    current_version_id
    ...

liturgy_version
    id
    liturgy_day_id
    source
    content_hash
    source_hash
    scraped_at
    payload
```

A estrutura final do banco ainda não foi fechada.

---

# 19. Validação entre fontes

A CNBB será considerada:

```text
PRIMARY
```

O Vatican News:

```text
VALIDATION
```

Exemplo:

```text
CNBB
First Reading = Ez 37,1-14
Gospel = Mt 22,34-40

Vatican News
First Reading = Ez 37,1-14
Gospel = Mt 22,34-40
```

Resultado:

```json
{
  "status": "VALID"
}
```

Se houver divergência:

```json
{
  "status": "REVIEW_REQUIRED",
  "warnings": [
    {
      "code": "GOSPEL_REFERENCE_MISMATCH",
      "message": "CNBB e Vatican News apresentam referências diferentes."
    }
  ]
}
```

Estados sugeridos:

```text
VALID
WARNING
REVIEW_REQUIRED
```

---

# 20. Endpoint interno do Spring

A proposta é utilizar um endpoint específico para importação:

```http
POST /internal/v1/liturgy/import
```

O Python enviará um único batch semanal/quinzenal.

Não fazer:

```text
POST /liturgy
POST /liturgy
POST /liturgy
...
```

para cada leitura/dia.

Preferência:

```text
1 batch
   ↓
Spring
   ↓
transaction
   ↓
validação
   ↓
upsert
```

---

# 21. Resposta esperada do Spring

Exemplo:

```json
{
  "importId": "01J...",
  "status": "SUCCESS",
  "processed": 14,
  "created": 10,
  "updated": 2,
  "unchanged": 2,
  "rejected": 0
}
```

---

# 22. DTO Java

Conceito:

```java
public record LiturgyImportRequest(
    String schemaVersion,
    String scraperVersion,
    Instant scrapedAt,
    Period period,
    List<LiturgyDayImport> days
) {}
```

E:

```java
public record LiturgyDayImport(
    LocalDate date,
    CelebrationImport celebration,
    LiturgicalSeasonImport liturgicalSeason,
    LiturgicalPartsImport parts,
    List<SourceImport> sources,
    ValidationImport validation
) {}
```

O processamento ficará em algo semelhante a:

```java
@Service
public class LiturgyImportService {

    @Transactional
    public ImportResult importBatch(LiturgyImportRequest request) {
        // validar
        // comparar hashes
        // criar/atualizar
        // registrar histórico
    }
}
```

---

# 23. Pydantic no Python

O Python também deverá validar o contrato antes de enviar.

Conceito:

```python
class LiturgyDay(BaseModel):
    date: date
    celebration: Celebration
    liturgical_season: LiturgicalSeason
    parts: LiturgicalParts
    sources: list[Source]
    validation: Validation
```

Assim teremos:

```text
Python
  ↓
Pydantic
  ↓
JSON
  ↓
Spring Boot
  ↓
Bean Validation
  ↓
PostgreSQL
```

Validação nos dois lados.

---

# 24. Tratamento de falhas

O scraper deve ter:

* timeout;
* retry;
* backoff;
* logs;
* status por fonte;
* erro por data;
* identificação da execução.

Exemplo:

```text
CNBB
 ↓
HTTP 500
 ↓
10s
 ↓
retry
 ↓
HTTP 500
 ↓
30s
 ↓
retry
 ↓
SUCCESS
```

Biblioteca considerada:

```text
tenacity
```

---

# 25. MVP

Não utilizar inicialmente:

* Kubernetes;
* Kafka;
* RabbitMQ;
* Redis;
* microservices adicionais;
* Playwright, salvo necessidade;
* banco próprio para o scraper.

O projeto é pequeno o suficiente para:

```text
VPS
+
Docker
+
Cron
+
Python scraper
+
Spring Boot
+
PostgreSQL
```

---

# 26. Questão de direitos autorais

Existe uma questão importante ainda não resolvida.

A plataforma da CNBB indica:

```text
© Todos os direitos reservados.
```

Além disso, os textos litúrgicos utilizam a tradução oficial no Brasil.

Existe diferença entre:

1. utilizar o scraper internamente;
2. redistribuir os textos integralmente através de uma API pública.

Antes de colocar uma API pública que disponibilize integralmente os textos, é necessário verificar:

* termos de uso;
* direitos de reprodução;
* direitos da tradução;
* eventual autorização da CNBB/Edições CNBB;
* possibilidade de redistribuição através de API.

Esta questão deve ser tratada antes do lançamento comercial/público.

---

# 27. Próximo passo recomendado

Ainda **não começar pelo código definitivo do scraper**.

Primeiro fazer uma investigação detalhada da estrutura real das páginas da CNBB e Vatican News.

Precisamos analisar uma semana real contendo diferentes tipos de celebração:

* dia comum;
* domingo;
* memória;
* festa;
* solenidade;
* dia com segunda leitura;
* dia com leituras alternativas;
* eventualmente celebrações próprias.

Mapear exatamente:

```text
LiturgyDay
 ├── date
 ├── celebration
 │    ├── name
 │    ├── type
 │    └── liturgicalColor
 │
 ├── liturgicalSeason
 │    ├── name
 │    └── week
 │
 ├── parts
 │    ├── entranceAntiphon
 │    ├── openingPrayer
 │    ├── readings
 │    │    ├── firstReading
 │    │    ├── psalm
 │    │    ├── secondReading
 │    │    ├── acclamation
 │    │    └── gospel
 │    ├── offertoryAntiphon
 │    ├── prayerOverOfferings
 │    ├── communionAntiphon
 │    └── prayerAfterCommunion
 │
 ├── sources
 │    ├── sourceHash
 │    └── contentHash
 │
 └── validation
```

Depois disso:

1. fechar o schema JSON;
2. criar os modelos Pydantic;
3. criar fixtures HTML;
4. implementar parser CNBB;
5. implementar parser Vatican News;
6. implementar normalização;
7. implementar validação cruzada;
8. implementar SHA-256;
9. implementar cliente HTTP para o Spring;
10. criar endpoint interno no Spring;
11. criar persistência/histórico;
12. criar Docker;
13. configurar cron no VPS.

---

# 28. Decisão atual resumida

### Backend

```text
Java
Spring Boot
PostgreSQL
```

### Scraper

```text
Python
httpx
BeautifulSoup/lxml
Pydantic
pytest
tenacity
Docker
```

### Fonte primária

```text
CNBB / Igreja em Oração
```

### Fonte secundária

```text
Vatican News
```

### Execução

```text
VPS
Cron
1x por semana
```

### Janela

```text
aproximadamente 14 dias
```

### Comunicação

```text
Python
   ↓
POST /internal/v1/liturgy/import
   ↓
Spring Boot
```

### Hash

```text
sourceHash = SHA-256 do conteúdo bruto

contentHash = SHA-256 do conteúdo litúrgico normalizado/canônico
```

### Persistência

```text
Spring Boot é o dono do banco.
Python não acessa diretamente o PostgreSQL da aplicação.
```

### Histórico

```text
Manter versões quando o contentHash mudar.
```

### Próxima atividade

```text
Investigar detalhadamente HTML/estrutura real da CNBB e Vatican News
e fechar o schema definitivo.
```
