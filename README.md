# Sistema de Avaliação de Desempenho (Django)

Aplicação web full-stack desenvolvida em Django com Bootstrap 5 para registro, edição, exclusão e acompanhamento de avaliações de desempenho, com critérios dinâmicos, ciclos/motivos personalizáveis e controle de acesso por perfil.

## Funcionalidades
- **Autenticação e perfis:** cadastro de usuários vinculado a `Colaborador` (`is_gestor`).
- **Critérios dinâmicos:** gestores e superusuários criam e desativam/excluem critérios (`CriterioAvaliacao`) sem quebrar o histórico de avaliações antigas.
- **Ciclo / Motivo flexível:** cada avaliação aceita `motivo_ciclo` personalizado (com fallback para `ciclo.titulo` ou `Avaliação pontual`).
- **CRUD completo de avaliações:** criação (`/avaliar/`), listagem no painel (`/`), edição (`/avaliacoes/<id>/editar/`) e exclusão (`/avaliacoes/<id>/excluir/`).
- **Métricas automáticas:** cálculo de `media_final` e `status_desempenho` via `@property` a partir de `NotaCriterio`.

## Controle de acesso
- **Gestor / Superusuário:** visualiza todas as avaliações, gerencia critérios, registra novas avaliações e edita/exclui registros (validado no servidor por `_usuario_pode_avaliar`).
- **Colaborador comum:** visualiza apenas as próprias avaliações no painel, sem acesso às rotas administrativas.

## Diagrama Entidade-Relacionamento (DER)

```mermaid
erDiagram
    USER {
        int id PK
        string username
        string first_name
        string email
        boolean is_superuser
    }
    COLABORADOR {
        int id PK
        int user_id FK
        string cargo
        string departamento
        boolean is_gestor
    }
    CICLO_AVALIACAO {
        int id PK
        string titulo
        date data_inicio
        date data_fim
        boolean ativo
    }
    CRITERIO_AVALIACAO {
        int id PK
        string nome
        string descricao
        boolean ativo
        datetime criado_em
    }
    AVALIACAO {
        int id PK
        int avaliado_id FK
        int avaliador_id FK
        int ciclo_id FK
        string motivo_ciclo
        text feedback
        datetime criado_em
    }
    NOTA_CRITERIO {
        int id PK
        int avaliacao_id FK
        int criterio_id FK
        decimal nota
    }

    USER ||--|| COLABORADOR : "perfil"
    USER ||--o{ AVALIACAO : "avaliador"
    COLABORADOR ||--o{ AVALIACAO : "avaliado"
    CICLO_AVALIACAO |o--o{ AVALIACAO : "ciclo_opcional"
    AVALIACAO ||--o{ NOTA_CRITERIO : "possui"
    CRITERIO_AVALIACAO ||--o{ NOTA_CRITERIO : "referencia"
```

## Como executar localmente
```bash
python -m venv venv
venv\Scripts\activate
pip install django
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py runserver
```

## Usuários de teste
- **Gestor (Carlos Eduardo Mendes):** `carlos.mendes` / `Gestor@2026`
- **Colaborador (Ana Beatriz Souza):** `ana.souza` / `Func@2026`