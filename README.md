# Frase a Frase

Sistema web para praticar a construção de frases em inglês com apoio de IA, voltado a estudantes da educação básica pública (Ideia 3: lacunas no ensino de gramática e na formação de frases).

**Problema:** muitos estudantes chegam ao ensino fundamental e médio com lacunas em gramática e vocabulário básicos, o que dificulta compreender e produzir textos em inglês. Nas turmas cheias, o professor tem pouco tempo para corrigir frase por frase.

**Usuários-alvo:** professores de inglês (escolhem o tópico gramatical que a turma precisa reforçar) e estudantes (praticam em trilhas).

**Papel da IA:** gerar exercícios de formação de frases em situações do dia a dia, corrigir as respostas do aluno e explicar o erro em português simples. A dificuldade sobe conforme o aluno acerta.

**Estado atual:** Sprint 4 — integração com persistência em banco de dados

Frontend em Next.js integrado à API FastAPI, com autenticação JWT, geração e correção de frases por IA e persistência relacional com SQLModel, PostgreSQL (Neon) para produção e SQLite para desenvolvimento local.

- **Frontend (Vercel):** https://frase-a-frase-flax.vercel.app
- **Backend / API (Render):** https://frase-a-frase-api.onrender.com
- **Documentação interativa (Swagger):** https://frase-a-frase-api.onrender.com/docs

> **Observação sobre o servidor gratuito:** como o backend está hospedado no plano gratuito do Render, o serviço entra em suspensão após 15 minutos de inatividade. A primeira requisição pode levar de 30 a 60 segundos para ativar o servidor.

---

## Evolução por Sprints

### Sprint 1 — Frontend em Next.js (dados mockados)
- componentes reutilizáveis (`frontend/components/`)
- formulário de resposta com feedback visual (acerto, erro e carregamento)
- formulário do professor para criar tópicos, com validação
- listagem de trilhas e de respostas
- gerenciamento de estado com Context API (`frontend/context/`)
- simulação inicial da correção por IA (`frontend/lib/feedback.js`)

### Sprint 2 — Backend em FastAPI e integração com IA
- criação da API REST em FastAPI (`backend/`)
- configurações por variáveis de ambiente (`backend/app/config.py`) e schemas Pydantic (`backend/app/schemas.py`)
- integração com modelo de IA compatível com `/chat/completions` (`backend/app/services/ai.py`)
- endpoints de geração de exercícios (`POST /api/generate`) e correção de frases (`POST /api/correct`)
- armazenamento inicial em memória (`backend/app/store.py`) e hospedagem no Render

### Sprint 3 — Autenticação JWT, Seed e integração em produção
**Backend:**
- Implementação da autenticação JWT, com endpoints de cadastro, login e consulta do usuário autenticado.
- Criação do módulo `backend/app/seed.py` com contas de demonstração e dados iniciais.
- Proteção dos endpoints com autenticação e controle de acesso por perfil (aluno e professor).
- Implementação dos endpoints de tópicos, tentativas e estatísticas.
- Configuração de `JWT_SECRET` e `CORS_ORIGINS` para o ambiente de produção.

**Frontend:**
- Criação das páginas de login e cadastro, integradas à autenticação JWT.
- Implementação do `AuthContext.jsx` para gerenciamento da sessão, recuperação do usuário autenticado e logout.
- Criação do `ProtectedRoute.jsx` para proteção das páginas de aluno e professor.
- Atualização do cabeçalho para exibir o nome, o perfil do usuário e o botão de logout.
- Centralização das requisições HTTP em `frontend/lib/api.js`, com envio automático do token JWT e tratamento de erros.
- Integração das trilhas e exercícios com os endpoints reais da API, substituindo os dados mockados.
- Integração da correção de frases com `POST /api/correct` e do histórico de tentativas com `GET /api/attempts`.
- Integração do formulário do professor com `POST /api/generate` para geração de exercícios com IA.
- Implementação do painel de desempenho da turma, utilizando `GET /api/stats` para exibir tentativas, acertos, erros e taxa de acerto.
- Implementação de estados de carregamento e mensagens de erro para melhorar a experiência do usuário.
- Remoção das rotas estáticas antigas de prática, utilizando identificadores dinâmicos dos tópicos fornecidos pelo backend.

**Integração e publicação:**
- Integração entre o frontend Next.js (Vercel) e o backend FastAPI (Render).
- Configuração da variável `NEXT_PUBLIC_API_URL` para comunicação entre os serviços.
- Validação da compilação de produção do frontend com `npm run build`.

### Sprint 4 — Persistência em Banco de Dados (PostgreSQL / Neon)
**Backend e Infraestrutura:**
- Substituição do armazenamento volátil em memória por persistência relacional utilizando **SQLModel / SQLAlchemy**.
- Modelagem das entidades `User`, `Topic`, `Exercise` e `Attempt` em `backend/app/models.py` e configuração de sessão/engine em `backend/app/database.py` (com suporte a PostgreSQL em produção e SQLite em desenvolvimento local).
- Adição do driver `psycopg[binary]` e suporte ao dialeto `postgresql+psycopg`, com `pool_pre_ping=True` para estabilidade de conexão.
- Injeção de sessões do banco de dados nas rotas de autenticação, geração de exercícios, correção e estatísticas.
- Criação de testes automatizados de persistência (`backend/teste_persistencia.py`).

**Banco de Dados em Produção e Validação:**
- Provisionamento e configuração do banco **PostgreSQL gerenciado na nuvem via Neon** (`neondb`).
- Configuração da variável `DATABASE_URL` no ambiente de produção do **Render** e inicialização automática das tabelas e dados base (`init_db`).
- Validação local da autenticação, consulta de trilhas, persistência de usuários após reinicialização e cálculo de estatísticas com tentativas simuladas. A validação da persistência após reinicialização em produção deve ser realizada separadamente.

---

## Funcionalidades

| Estudante | Professor |
| --- | --- |
| Cadastro e login | Login e acesso à área docente |
| Consulta de trilhas e exercícios | Geração de novas trilhas com IA |
| Correção de frases com feedback em português | Consulta dos tópicos disponíveis |
| Histórico e progresso individual | Painel de tentativas, acertos, erros e taxa de acerto |

## Arquitetura

```mermaid
flowchart LR
    U[Aluno ou professor] --> F[Next.js / Vercel]
    F -->|HTTPS / JSON / JWT| B[FastAPI / Render]
    B --> I[Gemini API]
    B --> S[Store / SQLModel]
    S --> D[(PostgreSQL / Neon)]
```

O frontend consome a API REST, que valida a autenticação e as permissões do usuário. O serviço de IA gera exercícios e avalia respostas. A camada `store.py` realiza as operações de persistência por meio das sessões fornecidas por `get_session`.

### Modelo de dados conceitual

```mermaid
erDiagram
    USER ||--o{ ATTEMPT : realiza
    TOPIC ||--o{ EXERCISE : contem
    EXERCISE ||--o{ ATTEMPT : recebe
```

- `User`: identidade, credenciais e perfil do usuário.
- `Topic`: tópico gramatical da trilha.
- `Exercise`: situação, dica, nível e sugestão de resposta.
- `Attempt`: resposta do estudante, resultado da correção e histórico.

O diagrama representa as associações conceituais, não todos os campos e restrições físicas das tabelas.

## Estrutura

```text
frontend/   Next.js (App Router) + Tailwind CSS
backend/    FastAPI + SQLModel + PostgreSQL (Neon)
```

---

## Como rodar o frontend

Requisitos: Node.js 20.9 ou superior.

```bash
cd frontend
npm install
cp .env.example .env.local   # edite e defina NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev                  # http://localhost:3000
```

Para gerar a versão estática (pasta `frontend/out/`):

```bash
npm run build
```

---

## Backend - Frase a Frase (FastAPI)

API com IA para gerar exercícios de inglês, corrigir frases dos estudantes e persistir o histórico e desempenho da turma.

### Estrutura

```text
backend/
  main.py                  ponto de entrada compatível com o deploy
  app/main.py              aplicação FastAPI, CORS e inicialização
  app/store.py             consultas e operações de persistência com SQLModel
  app/auth/                autenticação JWT e dependências de acesso
  app/config.py            configurações por variáveis de ambiente (DATABASE_URL, AI_*, JWT_*)
  app/database.py          engine SQLModel/SQLAlchemy, criação de tabelas e seed inicial
  app/models.py            modelos relacionais SQLModel (users, topics, exercises, attempts)
  app/schemas.py           schemas Pydantic (entrada e saída)
  app/routers/             endpoints (/api/auth/*, /api/correct, /api/generate, /api/topics, /api/attempts, /api/stats)
  app/services/ai.py       integração com a IA
  app/seed.py              dados iniciais e contas de demonstração
  teste_persistencia.py    testes automatizados de persistência no banco
```

### Rodar localmente

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # edite o .env e coloque a sua chave da IA e segredo JWT
uvicorn main:app --reload
```

### Windows (PowerShell)

A partir da raiz do repositório:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Edite o `.env` antes de iniciar a API. Para o frontend, abra outro terminal na raiz do projeto:

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Defina `NEXT_PUBLIC_API_URL=http://localhost:8000` no `.env.local`. Sem uma URL PostgreSQL configurada, utilize o SQLite local. A chave e o modelo da IA são necessários para testar a geração e a correção reais.

Documentação interativa: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Variáveis de ambiente

### Backend (`backend/.env` ou painel do Render)

| Variável | Para que serve |
| :--- | :--- |
| `DATABASE_URL` | String de conexão do banco (PostgreSQL no Neon em produção, ex.: `postgresql://usuario:senha@host.neon.tech/neondb?sslmode=require`, ou SQLite localmente) |
| `AI_API_KEY` | Chave da IA (só no servidor, nunca no repositório) |
| `AI_BASE_URL` | Endereço base de uma API compatível com `/chat/completions` |
| `AI_MODEL` | Nome do modelo do Gemini (ex.: `gemini-2.5-flash-lite`) |
| `JWT_SECRET` | Chave secreta usada para assinar e validar os tokens JWT |
| `CORS_ORIGINS` | Endereços do frontend autorizados, separados por vírgula (ex.: `https://frase-a-frase-flax.vercel.app,http://localhost:3000`) |

### Frontend (`frontend/.env.local` ou painel da Vercel)

| Variável | Para que serve |
| :--- | :--- |
| `NEXT_PUBLIC_API_URL` | Endereço base da API FastAPI, sem barra no final (`http://localhost:8000` localmente ou `https://frase-a-frase-api.onrender.com` em produção) |

---

## Contas de demonstração (Seed)

Na inicialização da aplicação (`init_db`), caso o banco ainda não possua os registros base, o módulo `app/seed.py` popula automaticamente os tópicos iniciais e duas contas padrão:

- **Aluno:** `aluno@fraseafrase.com` | **Senha:** `aluno123`
- **Professor:** `professor@fraseafrase.com` | **Senha:** `prof123`

---

## Endpoints

### Autenticação (JWT)
- `POST /api/auth/register`: cadastra um novo usuário (`student` ou `teacher`).
- `POST /api/auth/login`: login via JSON (usado pelo frontend), retorna o `access_token` JWT.
- `POST /api/auth/token`: login OAuth2 (usado pelo botão Authorize do `/docs`).
- `GET /api/auth/me`: retorna os dados do usuário autenticado via cabeçalho `Authorization: Bearer <token>`.

### Trilhas e desempenho
- `GET /api/topics`: lista os tópicos disponíveis e a quantidade de exercícios.
- `GET /api/topics/{topic_id}`: retorna um tópico com seus exercícios.
- `GET /api/attempts`: consulta o histórico de tentativas do usuário autenticado ou da turma, conforme o perfil.
- `GET /api/stats`: retorna estatísticas de desempenho, incluindo tentativas, acertos, erros, taxa de acerto e erros por tópico.

### `POST /api/correct`
```json
{ "exercise_id": "sp-1", "answer": "I wake up at 7 o'clock." }
```
Resposta:
```json
{ "correct": true, "feedback": "Muito bem! ...", "suggestion": "I wake up at 7 o'clock." }
```
Campos opcionais `situation` e `suggestion` também podem ser enviados para correção de exercícios avulsos.

### `POST /api/generate`
```json
{ "topic": "Present Continuous", "count": 5 }
```
`count` é opcional (1 a 10, padrão 5). Resposta:
```json
{ "topic_id": "topic-ab12cd34", "exercises": [ { "id": "gen-ab12cd34-1", "level": 1, "situation": "...", "hint": "...", "suggestion": "..." } ] }
```

### Códigos de erro
`401` credenciais inválidas, token ausente ou expirado, `403` acesso não permitido para o perfil, `422` dados inválidos, `404` exercício desconhecido, `502` falha na IA, `503` chave da IA não configurada.

---

## Testes e validação

### Teste automatizado de persistência

Execute a partir de `backend/`, utilizando um ambiente de teste local, sem credenciais do banco de produção:

```bash
python teste_persistencia.py
```

No Windows, sem ativar o ambiente virtual:

```powershell
.\.venv\Scripts\python.exe teste_persistencia.py
```

O teste local realizado na Sprint 4 apresentou duas tentativas simuladas, um acerto, um erro e taxa de acerto de 50%, com a mensagem `TODOS OS TESTES PASSARAM`.

### Roteiro de validação ponta a ponta

1. Criar uma conta de estudante e realizar login.
2. Consultar uma trilha e responder a um exercício.
3. Conferir o histórico de tentativas.
4. Entrar como professor, gerar uma trilha e consultar as estatísticas.
5. Reiniciar a API e verificar se os usuários, trilhas e tentativas continuam disponíveis.
6. Repetir em ambiente PostgreSQL de teste para validar a configuração de produção.

Os testes locais com SQLite não substituem a validação do PostgreSQL. As operações reais de IA dependem das credenciais configuradas no servidor.

## Segurança e configuração

- Não versionar arquivos `.env`, chaves de IA, segredos JWT ou credenciais do banco.
- Utilizar um segredo JWT próprio para cada ambiente.
- Restringir as origens CORS aos frontends autorizados.
- As contas de demonstração são destinadas à avaliação acadêmica; não utilizar suas senhas em contas reais.
- Em uma implantação aberta ao público, restringir a concessão do perfil de professor a usuários autorizados.

## Hospedagem

### Render (Backend, plano gratuito)
- **Root Directory:** `backend`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment:** `DATABASE_URL`, `AI_API_KEY`, `AI_BASE_URL`, `AI_MODEL`, `JWT_SECRET`, `CORS_ORIGINS`

### Neon (Banco de Dados PostgreSQL)
- **Projeto:** `frase-a-frase` (`neondb`)
- **Persistência:** tabelas `users`, `topics`, `exercises` e `attempts` gerenciadas pelo SQLModel.

### Vercel (Frontend)
- **Framework Preset:** Next.js
- **Root Directory:** `frontend`
- **Environment:** `NEXT_PUBLIC_API_URL=https://frase-a-frase-api.onrender.com`

---

## Equipe

- João Lucas Damato Drummond
- João Pedro de Oliveira Mendes Sereno
