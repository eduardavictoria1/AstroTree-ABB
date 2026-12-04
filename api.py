from pathlib import Path
from threading import RLock
from math import isfinite

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from bst_storage import (
    initialize_bst,
    save_bst,
    create_initial_bst,
    node_to_dict,
    dict_to_node
)

from bst_tree import BinarySearchTree


BASE_DIR = Path(__file__).resolve().parent


app = FastAPI(
    title="AstroTree ABB API",
    description="Explorador astronômico com árvore binária de busca tradicional",
    version="3.0.0"
)


tree = initialize_bst()
lock = RLock()


app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)


# ==========================================
# MODELOS DE DADOS
# ==========================================

class CelestialBody(BaseModel):

    name: str
    diameter: float
    category: str
    description: str = ""


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def serialize_node(node):

    if node is None:
        return None

    return {
        "name": node.name,
        "diameter": node.diameter,
        "category": node.category,
        "description": node.description,
        "height": node.height - 1,
        "balance_factor": tree.get_balance(node),
        "is_leaf": node.is_leaf(),
        "left": serialize_node(node.left),
        "right": serialize_node(node.right)
    }


def node_details(node):

    parent = tree.get_parent(node.diameter)

    children = [
        child.name
        for child in (node.left, node.right)
        if child is not None
    ]

    return {
        "name": node.name,
        "diameter": node.diameter,
        "category": node.category,
        "description": node.description,

        "parent": parent.name if parent else None,

        "left": node.left.name if node.left else None,

        "right": node.right.name if node.right else None,

        "children": children,

        "depth": tree.depth(node.diameter),

        "height": node.height - 1,

        "balance_factor": tree.get_balance(node),

        "is_root": node is tree.root,

        "is_leaf": node.is_leaf(),

        "path": tree.get_path(node.diameter)
    }


def find_node(name):

    node = tree.search_name(name)

    if node is None:

        raise HTTPException(
            status_code=404,
            detail="Corpo celeste não encontrado."
        )

    return node


def validate_body(body):

    if not body.name.strip():

        raise HTTPException(
            status_code=400,
            detail="O nome é obrigatório."
        )

    if "/" in body.name:

        raise HTTPException(
            status_code=400,
            detail="O nome não pode conter barras."
        )

    if not body.category.strip():

        raise HTTPException(
            status_code=400,
            detail="A categoria é obrigatória."
        )

    if not isfinite(body.diameter) or body.diameter <= 0:

        raise HTTPException(
            status_code=400,
            detail="O diâmetro deve ser positivo e finito."
        )


# ==========================================
# PÁGINA INICIAL
# ==========================================

@app.get("/", include_in_schema=False)
def home():

    return FileResponse(
        BASE_DIR / "templates" / "index.html"
    )


# ==========================================
# RETORNAR ÁRVORE
# ==========================================

@app.get("/api/tree")
def get_tree():

    with lock:

        return serialize_node(tree.root)


# ==========================================
# ESTATÍSTICAS
# ==========================================

@app.get("/api/statistics")
def get_statistics():

    with lock:

        total = tree.count_nodes()

        categories = {}

        for node in tree.preorder():

            category = node.category

            categories[category] = (
                categories.get(category, 0) + 1
            )

        return {
            "tree_type": "ABB",

            "root": tree.root.name if tree.root else None,

            "total_nodes": total,

            "height": tree.height(),

            "levels": tree.height() + 1,

            "leaves": len(tree.get_leaves()),

            "edges": max(0, total - 1),

            "balanced": tree.is_balanced(),
            "valid": tree.is_valid_bst(),

            "root_balance_factor": tree.get_balance(tree.root),

            "categories": categories
        }


# ==========================================
# BUSCAR POR NOME
# ==========================================

@app.get("/api/search/{name}")
def search_name(name: str):

    with lock:

        node = find_node(name)

        return node_details(node)


# ==========================================
# BUSCA BINÁRIA POR DIÂMETRO
# ==========================================

@app.get("/api/search-diameter/{diameter}")
def search_diameter(diameter: float):

    with lock:

        if not isfinite(diameter) or diameter <= 0:

            raise HTTPException(
                status_code=400,
                detail="Diâmetro inválido."
            )

        current = tree.root

        visited = []

        while current is not None:

            visited.append(current.name)

            if diameter == current.diameter:

                return {
                    "found": True,
                    "visited": visited,
                    "comparisons": len(visited),
                    "node": node_details(current)
                }

            # Maiores à esquerda
            if diameter > current.diameter:

                current = current.left

            # Menores à direita
            else:

                current = current.right

        return {
            "found": False,
            "visited": visited,
            "comparisons": len(visited),
            "node": None
        }


# ==========================================
# INSERÇÃO AUTOMÁTICA
# ==========================================

@app.post("/api/nodes", status_code=201)
def create_body(body: CelestialBody):

    with lock:

        validate_body(body)

        success, message = tree.insert(
            body.name,
            body.diameter,
            body.category,
            body.description
        )

        if not success:

            raise HTTPException(
                status_code=400,
                detail=message
            )

        save_bst(tree)

        return {
            "success": True,
            "message": message,
            "rotations": [],
            "balanced": tree.is_balanced(),
            "valid": tree.is_valid_bst()
        }


# ==========================================
# EDITAR CORPO CELESTE
# ==========================================

@app.put("/api/nodes/{name}")
def update_body(name: str, body: CelestialBody):

    global tree

    with lock:

        validate_body(body)

        node = find_node(name)

        same_name = tree.search_name(body.name)

        if same_name is not None and same_name is not node:

            raise HTTPException(
                status_code=400,
                detail="Já existe um nó com esse nome."
            )

        same_diameter = tree.search(body.diameter)

        if same_diameter is not None and same_diameter is not node:

            raise HTTPException(
                status_code=400,
                detail="Já existe um nó com esse diâmetro."
            )

        # Se o diâmetro não mudou, não é necessário
        # reorganizar a árvore.

        if body.diameter == node.diameter:

            node.name = body.name.strip()

            node.category = body.category.strip()

            node.description = body.description

            save_bst(tree)

            return {
                "success": True,
                "message": "Informações atualizadas.",
                "rotations": [],
                "balanced": tree.is_balanced(),
                "valid": tree.is_valid_bst()
            }

        # Se a chave mudou, remover e inserir novamente.

        candidate = BinarySearchTree()

        candidate.root = dict_to_node(
            node_to_dict(tree.root)
        )

        candidate.remove(node.diameter)

        success, message = candidate.insert(
            body.name,
            body.diameter,
            body.category,
            body.description
        )

        if not success:

            raise HTTPException(
                status_code=400,
                detail=message
            )

        save_bst(candidate)

        tree = candidate

        return {
            "success": True,
            "message": "Nó atualizado e árvore reorganizada.",
            "rotations": [],
            "balanced": tree.is_balanced(),
            "valid": tree.is_valid_bst()
        }


# ==========================================
# REMOVER CORPO CELESTE
# ==========================================

@app.delete("/api/nodes/{name}")
def delete_body(name: str):

    with lock:

        node = find_node(name)

        success, message = tree.remove(
            node.diameter
        )

        if not success:

            raise HTTPException(
                status_code=400,
                detail=message
            )

        save_bst(tree)

        return {
            "success": True,
            "message": message,
            "rotations": [],
            "balanced": tree.is_balanced(),
            "valid": tree.is_valid_bst()
        }


# ==========================================
# PERCURSOS DA ÁRVORE
# ==========================================

@app.get("/api/traversal/{algorithm}")
def traversal(algorithm: str):

    with lock:

        algorithms = {
            "preorder": (
                tree.preorder,
                "Pré-ordem"
            ),

            "inorder": (
                tree.inorder,
                "Em ordem"
            ),

            "postorder": (
                tree.postorder,
                "Pós-ordem"
            ),

            "bfs": (
                tree.bfs,
                "Percurso em largura"
            ),

            "dfs": (
                tree.preorder,
                "DFS em pré-ordem"
            )
        }

        if algorithm not in algorithms:

            raise HTTPException(
                status_code=400,
                detail="Algoritmo inválido."
            )

        method, description = algorithms[algorithm]

        nodes = method()

        return {
            "algorithm": algorithm,

            "description": description,

            "nodes": [
                node.name for node in nodes
            ],

            "diameters": [
                node.diameter for node in nodes
            ],

            "total": len(nodes)
        }


# ==========================================
# NÓS FOLHA
# ==========================================

@app.get("/api/leaves")
def get_leaves():

    with lock:

        return [
            {
                "name": node.name,
                "diameter": node.diameter,
                "category": node.category
            }

            for node in tree.get_leaves()
        ]


# ==========================================
# CAMINHO ATÉ UM NÓ
# ==========================================

@app.get("/api/path/{name}")
def get_path(name: str):

    with lock:

        node = find_node(name)

        path = tree.get_path(node.diameter)

        return {
            "destination": node.name,
            "path": path,
            "distance": len(path) - 1
        }


# ==========================================
# FILTRAR POR CATEGORIA
# ==========================================

@app.get("/api/category/{category}")
def search_category(category: str):

    with lock:

        return [
            {
                "name": node.name,
                "diameter": node.diameter,
                "category": node.category,
                "description": node.description
            }

            for node in tree.preorder()

            if node.category.casefold() == category.casefold()
        ]


# ==========================================
# VALIDAR ÁRVORE BINÁRIA DE BUSCA
# ==========================================

@app.get("/api/validate")
def validate_tree():

    with lock:

        valid = tree.is_valid_bst()

        return {
            "valid": valid,
            "balanced": tree.is_balanced() if valid else False,
            "tree_type": "ABB",
            "ordering": "Maiores à esquerda e menores à direita",
            "total_nodes": tree.count_nodes() if valid else None,
            "height": tree.height() if valid else None,
            "message": (
                "Estrutura da ABB válida."
                if valid
                else "Estrutura da ABB inválida."
            )
        }


# ==========================================
# COMPATIBILIDADE COM A INTERFACE ANTIGA (SEM ROTAÇÕES)
# ==========================================

@app.get("/api/rotations")
def get_rotations():

    with lock:

        return {
            "total": 0,
            "rotations": []
        }


# ==========================================
# RESTAURAR CATÁLOGO ORIGINAL
# ==========================================

@app.post("/api/reset")
def reset_tree():

    global tree

    with lock:

        candidate = create_initial_bst()

        save_bst(candidate)

        tree = candidate

        return {
            "success": True,
            "message": "Catálogo inicial da ABB restaurado.",
            "balanced": tree.is_balanced(),
            "valid": tree.is_valid_bst()
        }
