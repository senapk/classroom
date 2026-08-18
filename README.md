# GitHub Classroom Lite

CLI para criar repositórios privados de atividades universitárias a partir de um repositório template, usando a CLI oficial `gh`.

## Requisitos

- Python >= 3.12
- `gh` instalado e autenticado
- Permissão para criar repositórios na organização
- Permissão para adicionar outside collaborators

## Instalação local com pip ou uv

```bash
# opção de instalação usando pip
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

```bash
# opção de instalação usando uv
uv venv
source .venv/bin/activate
uv pip install -e .
uv sync
```

```bash
# para testar a instalação
classroom --help
```

## CSV

O arquivo deve possuir exatamente estas colunas obrigatórias (ou pelo menos estas duas):

```csv
nome,github_id
João Silva,joaosilva
Maria Souza,mariasilva
Pedro Lima,pedrolima
```

O nome do aluno **não é usado no nome do repositório**. Se algum github_id não existir no github, nenhuma operação será realizada.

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
  --students alunos.csv
```

O template também pode ser informado como URL:

```bash
--template https://github.com/UFCQ-POO/atividade-01-template
```

### Dry run

```bash
classroom \
  --organization UFCQ-POO \
  --activity atividade-01 \
  --template UFCQ-POO/atividade-01-template \
  --students alunos.csv \
  --dry-run
```

Nenhuma alteração é feita no GitHub.

### Execução sem confirmação

```bash
classroom ... --yes
```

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

## Bugs conhecidos

Em alguns momentos, não sei se por conta de bloqueios do github a realização de muitas operações em lote ou problemas de rede, pode dar aviso de "repositório template não encontrado" ou "erro na criação e compartilhamento".