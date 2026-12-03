
# AstroTree AVL

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![AVL](https://img.shields.io/badge/Data_Structure-AVL-8B5CF6?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-28_passed-success?style=for-the-badge)

## Sobre o projeto

O AstroTree é uma aplicação educacional que une astronomia
e computação para demonstrar o funcionamento de uma Árvore
Binária de Busca Autobalanceável (AVL).

O sistema permite cadastrar, organizar, pesquisar e comparar
corpos celestes, utilizando seus diâmetros como chave de
ordenação.

A aplicação foi desenvolvida no contexto da disciplina de
Estruturas de Dados do curso de Engenharia de Software.

## Problema

A organização e a localização de informações em grandes
catálogos podem exigir muitas comparações quando são
utilizadas estruturas de dados não ordenadas.

## Solução

O AstroTree utiliza uma árvore AVL para organizar os corpos
celestes de acordo com seus diâmetros, garantindo uma
estrutura ordenada e balanceada.

Cada nó representa um corpo celeste e possui:

- Nome;
- Diâmetro em quilômetros;
- Categoria;
- Descrição;
- Referência ao filho esquerdo;
- Referência ao filho direito;
- Altura utilizada no balanceamento.

A ordenação segue a convenção:

- Valores maiores à esquerda;
- Valores menores à direita;
- No máximo dois filhos por nó;
- Ausência de ciclos;
- Balanceamento automático por rotações.

## Funcionalidades

- Visualização gráfica e interativa da árvore AVL;
- Cadastro, edição e remoção de corpos celestes;
- Busca binária por diâmetro;
- Pesquisa por nome;
- Contagem de comparações durante a busca;
- Balanceamento automático;
- Histórico das últimas rotações;
- Identificação de nós folha;
- Cálculo de altura e profundidade;
- Visualização do fator de balanceamento;
- Identificação do caminho entre a raiz e um nó;
- Validação da estrutura AVL;
- Persistência de dados em JSON;
- Controle de zoom;
- Animação dos algoritmos de percurso.

## Estruturas de Dados

### Percursos implementados

| Algoritmo | Ordem de visita |
|---|---|
| Pré-ordem | Raiz, esquerda, direita |
| Em ordem | Esquerda, raiz, direita |
| Pós-ordem | Esquerda, direita, raiz |
| BFS | Percurso por níveis |

Como a árvore utiliza maiores à esquerda e menores à
direita, o percurso em ordem retorna os elementos em
ordem decrescente de diâmetro.

### Balanceamento AVL

O fator de balanceamento é calculado pela diferença entre
as alturas das subárvores esquerda e direita.

FB = altura esquerda - altura direita

Para cada nó de uma AVL válida, o fator de balanceamento
deve ser -1, 0 ou +1.

O sistema implementa os quatro casos de rotação:

- LL: rotação simples à direita;
- RR: rotação simples à esquerda;
- LR: rotação dupla esquerda-direita;
- RL: rotação dupla direita-esquerda.

### Complexidade

| Operação | Complexidade |
|---|---|
| Busca binária por diâmetro | O(log n) |
| Busca por nome | O(n) |
| Inserção interna na AVL | O(log n) |
| Remoção interna na AVL | O(log n) |
| Percursos | O(n) |
| Validação da estrutura | O(n) |

O cadastro completo possui custo adicional de O(n) devido
à verificação de nomes duplicados.

A persistência em JSON também exige percorrer os nós
da árvore.

## Tecnologias utilizadas

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- JSON

### Frontend

- HTML5
- CSS3
- JavaScript
- SVG

### Qualidade de Software

- Unittest
- Testes unitários
- Testes de integração
- Validação de estrutura de dados

## Arquitetura

    AstroTree/
    ├── static/
    │   ├── script.js
    │   └── style.css
    ├── templates/
    │   └── index.html
    ├── api.py
    ├── avl_node.py
    ├── avl_tree.py
    ├── avl_storage.py
    ├── test_avl.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

Os arquivos da implementação original de árvore genérica
também foram preservados no projeto.

## Como executar

### 1. Criar o ambiente virtual

    python -m venv .venv

### 2. Ativar o ambiente virtual no Windows

    .\.venv\Scripts\Activate.ps1

### 3. Instalar as dependências

    python -m pip install -r requirements.txt

### 4. Iniciar o servidor

    python -m uvicorn api:app --reload --port 8001

### 5. Acessar a aplicação

Interface web:

http://127.0.0.1:8001

Documentação da API:

http://127.0.0.1:8001/docs

O catálogo astronômico inicial é criado automaticamente
na primeira execução.

## Testes automatizados

Para executar os testes da árvore AVL:

    python -m unittest test_avl -v

A implementação possui 28 testes unitários aprovados,
abrangendo:

- Inserção;
- Remoção;
- Busca;
- Ordenação binária;
- Balanceamento;
- Rotações simples e duplas;
- Percursos;
- Altura e profundidade;
- Detecção de ciclos;
- Validação de entradas;
- Múltiplas inserções e remoções.

## API REST

| Método | Endpoint | Função |
|---|---|---|
| GET | /api/tree | Retornar a árvore |
| GET | /api/statistics | Consultar estatísticas |
| GET | /api/search/{name} | Pesquisar por nome |
| GET | /api/search-diameter/{diameter} | Busca binária |
| POST | /api/nodes | Cadastrar corpo celeste |
| PUT | /api/nodes/{name} | Editar corpo celeste |
| DELETE | /api/nodes/{name} | Remover corpo celeste |
| GET | /api/traversal/{algorithm} | Executar percurso |
| GET | /api/leaves | Identificar folhas |
| GET | /api/path/{name} | Consultar caminho |
| GET | /api/category/{category} | Filtrar categoria |
| GET | /api/validate | Validar a estrutura AVL |
| GET | /api/rotations | Consultar rotações |
| POST | /api/reset | Restaurar catálogo inicial |

## Evolução do projeto

O AstroTree foi inicialmente desenvolvido utilizando uma
árvore genérica para representar relações astronômicas.

Posteriormente, o projeto evoluiu para uma árvore binária
de busca autobalanceável, incorporando ordenação numérica,
busca binária, rotações e novos algoritmos de percurso.

## Observações

Os diâmetros utilizados são valores aproximados para
finalidades educacionais.

As conexões da árvore representam relações de ordenação
numérica, e não relações orbitais entre corpos celestes.

A implementação atual utiliza diâmetros únicos como chaves.

Uma árvore AVL balanceada não é necessariamente uma
árvore binária perfeita.

A aplicação é destinada ao uso acadêmico e local.

---

## Desenvolvedora

**Eduarda Victória Feitosa da Silva**

Estudante de Engenharia de Software

Centro Universitário Católica do Tocantins

Projeto acadêmico — Estruturas de Dados | 2026
