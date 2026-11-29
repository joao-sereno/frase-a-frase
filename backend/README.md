
# Backend - Frase a Frase (FastAPI)

API com inteligência artificial para gerar exercícios de inglês,
corrigir frases dos estudantes e acompanhar o desempenho da turma.

A partir da Sprint 4, a aplicação utiliza persistência de dados
com SQLModel, PostgreSQL (Neon) e SQLite para desenvolvimento local.

## Tecnologias

- Python 3
- FastAPI
- SQLModel
- SQLAlchemy
- PostgreSQL (Neon)
- SQLite
- JWT
- Gemini API
- Uvicorn

## Estrutura

```text
backend/
  app/
    main.py              Aplicação FastAPI, CORS e rotas de status
    config.py            Configurações por variáveis de ambiente
    database.py          Conexão, sessões e inicialização do banco
    models.py            Modelos relacionais do SQLModel
    schemas.py           Schemas Pydantic de entrada e saída
    seed.py              Dados iniciais de demonstração
    store.py             Camada de persistência de dados
    auth/
      security.py        Senhas e tokens JWT
      dependencies.py    Autenticação e controle de permissões
    routers/
      auth.py            Cadastro e autenticação
      exercises.py       Correção e geração de exercícios
      study.py           Trilhas, tentativas e estatísticas
    services/
      ai.py              Integração com a inteligência artificial
  teste_persistencia.py  Testes automatizados de persistência
  requirements.txt      Dependências do projeto
  .env.example          Exemplo de configuração do ambiente
```

## Rodar localmente

### Linux e macOS

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Windows (PowerShell)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Configure as variáveis necessárias no arquivo `.env`.

Documentação interativa: http://localhost:8000/docs

## Variáveis de ambiente

| Variável | Para que serve |
|---|---|
| `AI_API_KEY` | Chave da inteligência artificial |
| `AI_BASE_URL` | Endereço base da API de inteligência artificial |
| `AI_MODEL` | Nome do modelo utilizado |
| `CORS_ORIGINS` | Endereços autorizados do frontend |
| `DATABASE_URL` | URL de conexão com o banco de dados |
| `JWT_SECRET` | Chave secreta utilizada na autenticação JWT |

As credenciais devem permanecer no arquivo `.env` ou nas
variáveis de ambiente do servidor, nunca no repositório.

## Banco de dados

A aplicação utiliza SQLModel para realizar operações de
persistência em um banco de dados relacional.

- Desenvolvimento local: SQLite.
- Produção: PostgreSQL hospedado no Neon.

As tabelas são criadas durante a inicialização da aplicação.
Os dados iniciais são inseridos sem duplicar registros existentes.

### Modelos

- User: usuários, credenciais e permissões.
- Topic: tópicos e trilhas de estudo.
- Exercise: exercícios associados às trilhas.
- Attempt: respostas, correções e histórico de desempenho.

As sessões do banco são fornecidas aos endpoints por meio
da injeção de dependências do FastAPI, utilizando `get_session`.

## Autenticação

A autenticação utiliza tokens JWT do tipo Bearer.

Os usuários possuem dois perfis:

- Student: acesso às trilhas, exercícios e desempenho individual.
- Teacher: acesso à geração de trilhas e ao desempenho da turma.

## Endpoints

### Autenticação

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/api/auth/register` | Cadastro de usuário |
| POST | `/api/auth/login` | Login via JSON |
| POST | `/api/auth/token` | Login OAuth2 |
| GET | `/api/auth/me` | Dados do usuário autenticado |

### Inteligência artificial

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/api/correct` | Correção de uma resposta |
| POST | `/api/generate` | Geração de trilhas pelo professor |

#### POST /api/correct

```json
{
  "exercise_id": "sp-1",
  "answer": "I wake up at 7 o'clock."
}
```

Exemplo de resposta:

```json
{
  "correct": true,
  "feedback": "Muito bem!",
  "suggestion": "I wake up at 7 o'clock."
}
```

Os campos `situation` e `suggestion` também podem ser enviados
para a correção de exercícios avulsos.

As tentativas corrigidas são armazenadas no banco de dados.

#### POST /api/generate

```json
{
  "topic": "Present Continuous",
  "count": 5
}
```

O endpoint é restrito aos professores.

As trilhas e os exercícios gerados são armazenados no banco
e disponibilizados aos alunos.

Exemplo de resposta:

```json
{
  "topic_id": "topic-ab12cd34",
  "exercises": [
    {
      "id": "gen-ab12cd34-1",
      "level": 1,
      "situation": "...",
      "hint": "...",
      "suggestion": "..."
    }
  ]
}
```

### Trilhas e desempenho

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/topics` | Lista as trilhas |
| GET | `/api/topics/{topic_id}` | Detalhes e exercícios da trilha |
| GET | `/api/attempts` | Histórico de tentativas |
| GET | `/api/stats` | Estatísticas de desempenho |

### Status

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/` | Informações da API |
| GET | `/health` | Status da aplicação |

## Códigos HTTP

| Código | Descrição |
|---|---|
| 200 | Requisição bem-sucedida |
| 201 | Usuário cadastrado |
| 400 | Requisição inválida ou e-mail duplicado |
| 401 | Falha de autenticação |
| 403 | Acesso não autorizado ao recurso |
| 404 | Recurso não encontrado |
| 422 | Dados inválidos |
| 500 | Erro interno do servidor |
| 502 | Falha na comunicação com a IA |
| 503 | Inteligência artificial não configurada |

## Testes de persistência

Para executar os testes automatizados:

```bash
python teste_persistencia.py
```

No Windows:

```powershell
.\.venv\Scripts\python.exe teste_persistencia.py
```

O teste utiliza um banco SQLite temporário e verifica:

- Cadastro e recuperação de usuários.
- Criação e recuperação de trilhas.
- Criação e recuperação de exercícios.
- Registro e recuperação de tentativas.
- Cálculo de estatísticas.
- Persistência após fechamento e reabertura do banco.

As correções utilizadas nesse teste são simuladas, permitindo
validar a persistência sem depender da inteligência artificial.

## Hospedagem (Render)

- Root Directory: `backend`
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Variáveis de ambiente:

- AI_API_KEY
- AI_BASE_URL
- AI_MODEL
- CORS_ORIGINS
- DATABASE_URL
- JWT_SECRET

O banco PostgreSQL de produção é hospedado no Neon.

## Sprint 4

Principais melhorias:

- Substituição do armazenamento em memória por banco relacional.
- Persistência de usuários, trilhas, exercícios e tentativas.
- Injeção de sessões do banco nos endpoints.
- Integração da autenticação com o banco de dados.
- Manutenção da compatibilidade com o frontend.
- Implementação de testes automatizados de persistência.
