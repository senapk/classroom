# GitHub Classroom Lite

CLI simples para criar repositórios privados de atividades a partir de um repositório template do GitHub.

A ferramenta usa a CLI oficial `gh`, valida a lista de alunos antes de criar repositórios e pode ser executada novamente com o mesmo CSV sem sobrescrever repositórios existentes.

## Requisitos

- Python >= 3.12
- `gh` instalado e autenticado
- Permissão para criar repositórios na organização
- Permissão para adicionar outside collaborators

Para autenticar o `gh`:

```bash
gh auth login
gh auth status
```

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Com `uv`:

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

```bash
classroom --help
```

## CSV

O arquivo deve possuir as colunas `nome` e `github_id`:

```csv
nome,github_id
João Silva,joaosilva
Maria Souza,mariasilva
Pedro Lima,pedrolima
```

O nome do aluno **não é usado no nome do repositório**.

Por padrão, a execução é interrompida se houver linha inválida, `github_id` duplicado ou usuário inexistente no GitHub. Isso evita criar repositórios para apenas parte da turma sem perceber.

Se quiser ignorar linhas incompletas do CSV:

```bash
classroom ... --skip-invalid
```

## Nome dos repositórios

Para cada aluno:

```text
<organization>/<activity>-<github_id>
```

Exemplo:

```text
UFCQ-POO/atividade-01-joaosilva
```

## Uso

```bash
classroom \
  --organization UFCQ-POO \
  --activity atividade-01 \
  --template UFCQ-POO/atividade-01-template \
  --students alunos.csv \
  --dry-run
```

O template também pode ser informado como URL:

```bash
--template https://github.com/UFCQ-POO/atividade-01-template
```

Depois de conferir o plano, execute de verdade:

```bash
classroom \
  --organization UFCQ-POO \
  --activity atividade-01 \
  --template UFCQ-POO/atividade-01-template \
  --students alunos.csv \
  --yes
```

Sem `--yes`, a ferramenta pede confirmação antes de criar repositórios.

## Dry run

Use `--dry-run` para verificar organização, template, usuários e nomes de repositórios sem criar nada no GitHub.

## Idempotência

A ferramenta pode ser executada repetidamente com o mesmo CSV.

Se o repositório já existir, ele não é recriado nem sobrescrito. A ferramenta apenas garante que o aluno esteja configurado como outside collaborator com permissão `push`.

Isso permite adicionar novos alunos ao CSV e executar novamente:

```text
execução 1: 30 alunos → 30 repositórios criados
execução 2: 32 alunos → 30 existentes + 2 novos
execução 3: 32 alunos → nenhum novo
```

## Permissões

Os repositórios são criados como `private`. Cada aluno é adicionado como outside collaborator com permissão `push`.

O GitHub pode exigir que o aluno aceite o convite de colaboração antes de conseguir acessar o repositório.

## Desenvolvimento

```bash
pip install -e ".[dev]"
pytest
```

## Troubleshooting

### GitHub CLI não encontrado

Instale a CLI oficial:

```bash
gh --version
```

### GitHub CLI não autenticado

Execute:

```bash
gh auth login
gh auth status
```

### Organização, template ou usuário não encontrado

Confira se:

- o nome da organização está correto;
- sua conta tem acesso à organização;
- o repositório template existe e está acessível;
- todos os `github_id` do CSV existem no GitHub.
