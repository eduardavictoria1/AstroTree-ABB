
import json

from pathlib import Path
from avl_node import AVLNode
from avl_tree import AVLTree


FILE_PATH = Path(__file__).resolve().parent / "avl_data.json"


# Converter os nós em dicionários
def node_to_dict(node):

    if node is None:
        return None

    return {
        "name": node.name,
        "diameter": node.diameter,
        "category": node.category,
        "description": node.description,
        "height": node.height,
        "left": node_to_dict(node.left),
        "right": node_to_dict(node.right)
    }


# Reconstruir os nós da árvore
def dict_to_node(data):

    if data is None:
        return None

    node = AVLNode(
        data["name"],
        data["diameter"],
        data["category"],
        data.get("description", "")
    )

    node.height = data["height"]

    node.left = dict_to_node(data["left"])

    node.right = dict_to_node(data["right"])

    return node


# Salvar a árvore AVL
def save_avl(tree):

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


# Carregar a árvore AVL
def load_avl():

    if not FILE_PATH.exists():
        return None

    with open(FILE_PATH, "r", encoding="utf-8") as file:

        data = json.load(file)

    tree = AVLTree()

    tree.root = dict_to_node(data)

    if not tree.is_balanced():

        raise ValueError(
            "O arquivo contém uma estrutura AVL inválida."
        )

    return tree


# Criar catálogo astronômico inicial
def create_initial_avl():

    tree = AVLTree()

    bodies = [

        ("Mercúrio", 4879, "Planeta",
         "Planeta mais próximo do Sol."),

        ("Vênus", 12104, "Planeta",
         "Planeta com uma atmosfera densa."),

        ("Terra", 12742, "Planeta",
         "Planeta onde vivemos."),

        ("Marte", 6779, "Planeta",
         "Conhecido como planeta vermelho."),

        ("Júpiter", 139820, "Planeta",
         "Maior planeta do Sistema Solar."),

        ("Saturno", 116460, "Planeta",
         "Conhecido por seus anéis."),

        ("Urano", 50724, "Planeta",
         "Gigante de gelo."),

        ("Netuno", 49244, "Planeta",
         "Planeta mais distante do Sol."),

        ("Sol", 1392700, "Estrela",
         "Estrela central do Sistema Solar."),

        ("Lua", 3474, "Satélite Natural",
         "Satélite natural da Terra."),

        ("Plutão", 2377, "Planeta Anão",
         "Planeta anão do Cinturão de Kuiper."),

        ("Ceres", 939, "Planeta Anão",
         "Planeta anão do cinturão de asteroides."),

        ("Europa", 3122, "Satélite Natural",
         "Satélite natural de Júpiter."),

        ("Ganimedes", 5268, "Satélite Natural",
         "Maior satélite natural do Sistema Solar."),

        ("Titã", 5149, "Satélite Natural",
         "Maior satélite natural de Saturno.")
    ]

    for name, diameter, category, description in bodies:

        success, message = tree.insert(
            name,
            diameter,
            category,
            description
        )

        if not success:
            raise ValueError(message)

    return tree


# Inicializar ou recuperar os dados
def initialize_avl():

    tree = load_avl()

    if tree is None:

        tree = create_initial_avl()

        save_avl(tree)

    return tree


# Testar armazenamento
if __name__ == "__main__":

    tree = initialize_avl()

    tree.display()

    print("\n" + "=" * 45)

    print("Total de nós:", tree.count_nodes())

    print("Altura:", tree.height())

    print("Folhas:", len(tree.get_leaves()))

    print("Árvore balanceada:", tree.is_balanced())

    print("\nPercurso em ordem:")

    for node in tree.inorder():

        print(f"{node.name}: {node.diameter} km")

    print("\nDados carregados com sucesso!")
