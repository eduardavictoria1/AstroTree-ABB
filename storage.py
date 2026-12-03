
import json
from pathlib import Path

from node import Node
from tree import Tree


FILE_PATH = Path(__file__).resolve().parent / "data.json"


# Converter um nó em dicionário
def node_to_dict(node):

    return {
        "name": node.name,
        "category": node.category,
        "description": node.description,
        "children": [
            node_to_dict(child)
            for child in node.children
        ]
    }


# Converter um dicionário em nó
def dict_to_node(data):

    node = Node(
        data["name"],
        data["category"],
        data.get("description", "")
    )

    for child_data in data.get("children", []):

        child = dict_to_node(child_data)

        node.add_child(child)

    return node


# Salvar a árvore
def save_tree(tree):

    data = node_to_dict(tree.root)

    temporary_file = FILE_PATH.with_suffix(".tmp")

    with open(temporary_file, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )

    temporary_file.replace(FILE_PATH)


# Carregar a árvore
def load_tree():

    if not FILE_PATH.exists():
        return None

    with open(FILE_PATH, "r", encoding="utf-8") as file:

        data = json.load(file)

    tree = Tree(
        data["name"],
        data["category"],
        data.get("description", "")
    )

    tree.root = dict_to_node(data)

    return tree
