
# AstroTree — Explorador Astronômico

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![BST](https://img.shields.io/badge/Binary_Search_Tree-8B5CF6?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-32_passed-success?style=for-the-badge)

## Sobre o projeto

O AstroTree é uma aplicação educacional que une astronomia
e estruturas de dados por meio da implementação de uma
Árvore Binária de Busca (ABB), também conhecida como
Binary Search Tree (BST).

O sistema permite cadastrar, organizar, pesquisar e
comparar corpos celestes utilizando seus diâmetros
como chave de ordenação.

Projeto desenvolvido para a disciplina de Estruturas
de Dados do curso de Engenharia de Software.

## Problema

A busca por informações em catálogos não ordenados
pode exigir a comparação de todos os elementos
até encontrar o registro desejado.

## Solução

Utilizamos uma Árvore Binária de Busca para organizar
os corpos celestes de acordo com seus diâmetros.

Cada corpo celeste representa um nó da árvore,
seguindo as seguintes regras:

- Valores maiores ficam à esquerda.
- Valores menores ficam à direita.
- Cada nó possui no máximo dois filhos.
- Cada nó, exceto a raiz, possui apenas um pai.
- A estrutura não permite ciclos.
- Cada diâmetro é uma chave única.

A posição dos elementos é determinada automaticamente
pelas comparações realizadas durante a inserção.

A implementação utiliza uma ABB tradicional,
sem rotações ou balanceamento automático.

## Funcionalidades

- Visualização gráfica e interativa da árvore;
- Cadastro de corpos celestes;
- Edição e remoção de nós;
- Busca binária por diâmetro;
- Pesquisa por nome;
- Contagem de comparações durante a busca;
- Animação dos caminhos percorridos;
- Identificação de nós folha;
- Identificação do nó pai e dos filhos;
- Cálculo de altura e profundidade;
- Fator de balanceamento informativo;
- Validação da estrutura;
- Estatísticas da árvore;
- Persistência dos dados em JSON;
- Controle de zoom;
- Restauração do catálogo inicial.

## Estrutura dos nós

Cada nó armazena:

- Nome;
- Diâmetro em quilômetros;
- Categoria;
- Descrição;
- Referência ao filho esquerdo;
- Referência ao filho direito;
- Altura.

## Exemplo de organização

              Terra (12742)
               /         \
      Júpiter (139820)   Marte (6779)
              /
       Sol (1392700)

Os elementos maiores são inseridos à esquerda
e os menores à direita.

As conexões representam a ordenação por diâmetro,
e não relações orbitais.

## Algoritmos de percurso

| Percurso | Ordem de visita |
|---|---|
| Pré-ordem | Raiz, esquerda e direita |
| Em ordem | Esquerda, raiz e direita |
| Pós-ordem | Esquerda, direita e raiz |
| BFS | Percurso por níveis |

O percurso em ordem retorna os corpos celestes
em ordem decrescente de diâmetro.

## Busca binária

A busca começa pela raiz e compara o diâmetro
procurado com o diâmetro do nó atual.

- Se forem iguais, o elemento foi encontrado.
- Se for maior, a busca segue à esquerda.
- Se for menor, a busca segue à direita.
- Se não existir outro nó, o elemento não foi encontrado.

A interface permite acompanhar visualmente cada
comparação realizada pelo algoritmo.

## Complexidade computacional

| Operação | Caso favorável com árvore balanceada | Pior caso |
|---|---|---|
| Busca por diâmetro | O(log n) | O(n) |
| Inserção na estrutura | O(log n) | O(n) |
| Remoção na estrutura | O(log n) | O(n) |
| Busca por nome | O(n) | O(n) |
| Percursos | O(n) | O(n) |

As operações de busca por chave, inserção e remoção
dependem da altura da árvore, sendo representadas
por O(h).

O cadastro completo também verifica nomes duplicados,
o que exige uma busca adicional de O(n).

A gravação dos dados em JSON possui custo adicional
de O(n).

Uma ABB tradicional pode ficar desbalanceada
dependendo da ordem de inserção dos elementos.

O balanceamento não é uma condição obrigatória
para que a estrutura seja considerada válida.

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

### Testes

- Unittest
- Testes unitários
- Validação de estrutura de dados

## Organização do projeto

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

Os nomes de alguns arquivos foram preservados
da implementação anterior para manter a
compatibilidade entre os módulos.

A implementação atual utiliza a classe
BinarySearchTree, sem balanceamento automático.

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

## Testes automatizados

Para executar os testes:

    python -m unittest test_avl -v

### Resultado

    Ran 32 tests in 0.095s

    OK

Todos os 32 testes unitários foram aprovados.

Os testes abrangem:

- Inserção;
- Remoção de nós;
- Busca por nome e diâmetro;
- Ordenação binária;
- Percursos;
- Altura e profundidade;
- Identificação de folhas;
- Detecção de ciclos;
- Detecção de nós compartilhados;
- Validação de subárvores;
- Tratamento de valores duplicados;
- Validação de entradas;
- Múltiplas inserções e remoções;
- Ausência de rotações automáticas;
- Validação de árvores desbalanceadas.

## Objetivo educacional

Demonstrar a aplicação prática dos conceitos
de árvores binárias de busca, utilizando uma
interface interativa que permite acompanhar
o funcionamento dos algoritmos.

Os valores astronômicos são aproximados e
utilizados para fins educacionais.

---

## Desenvolvedora

**Eduarda Victória Feitosa da Silva**

Engenharia de Software

Centro Universitário Católica do Tocantins

Estruturas de Dados | 2026
