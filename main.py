
import os
import json

from tree import Tree
from storage import save_tree, load_tree


def clear():

    os.system("cls" if os.name == "nt" else "clear")


def pause():

    input("\nPressione ENTER para continuar...")


def header(title):

    clear()

    print("=" * 58)
    print("                    A S T R O T R E E")
    print("            Sistema de Exploração Astronômica")
    print("=" * 58)
    print(f"\n{title}\n")


# Criar árvore com dados iniciais
def create_initial_tree():

    tree = Tree(
        "Via Láctea",
        "Galáxia",
        "Galáxia onde está localizado o Sistema Solar."
    )

    data = [
        ("Via Láctea", "Sistema Solar", "Sistema Planetário",
         "Sistema planetário que contém a Terra."),

        ("Sistema Solar", "Sol", "Estrela",
         "Estrela central do Sistema Solar."),

        ("Sol", "Mercúrio", "Planeta",
         "Planeta mais próximo do Sol."),

        ("Sol", "Vênus", "Planeta",
         "Planeta com uma atmosfera densa."),

        ("Sol", "Terra", "Planeta",
         "Planeta onde vivemos."),

        ("Sol", "Marte", "Planeta",
         "Conhecido como planeta vermelho."),

        ("Sol", "Júpiter", "Planeta",
         "Maior planeta do Sistema Solar."),

        ("Sol", "Saturno", "Planeta",
         "Conhecido pelo seu sistema de anéis."),

        ("Sol", "Urano", "Planeta",
         "Gigante de gelo com grande inclinação axial."),

        ("Sol", "Netuno", "Planeta",
         "Planeta mais distante do Sol."),

        ("Sol", "Plutão", "Planeta Anão",
         "Planeta anão localizado no Cinturão de Kuiper."),

        ("Sol", "Ceres", "Planeta Anão",
         "Planeta anão localizado no cinturão de asteroides."),

        ("Terra", "Lua", "Satélite Natural",
         "Satélite natural da Terra."),

        ("Marte", "Fobos", "Satélite Natural",
         "Satélite natural de Marte."),

        ("Marte", "Deimos", "Satélite Natural",
         "Satélite natural de Marte."),

        ("Júpiter", "Io", "Satélite Natural",
         "Satélite conhecido por sua atividade vulcânica."),

        ("Júpiter", "Europa", "Satélite Natural",
         "Satélite com uma superfície de gelo."),

        ("Júpiter", "Ganimedes", "Satélite Natural",
         "Maior satélite natural do Sistema Solar."),

        ("Júpiter", "Calisto", "Satélite Natural",
         "Satélite com superfície repleta de crateras."),

        ("Saturno", "Titã", "Satélite Natural",
         "Maior satélite natural de Saturno."),

        ("Saturno", "Encélado", "Satélite Natural",
         "Satélite conhecido por seus jatos de material gelado."),

        ("Urano", "Titânia", "Satélite Natural",
         "Maior satélite natural de Urano."),

        ("Urano", "Oberon", "Satélite Natural",
         "Um dos principais satélites de Urano."),

        ("Netuno", "Tritão", "Satélite Natural",
         "Maior satélite natural de Netuno."),

        ("Plutão", "Caronte", "Satélite Natural",
         "Maior satélite natural de Plutão.")
    ]

    for parent, name, category, description in data:

        success, message = tree.insert(
            parent,
            name,
            category,
            description
        )

        if not success:
            raise ValueError(message)

    return tree


# Cadastrar corpo celeste
def insert_body(tree):

    header("CADASTRAR CORPO CELESTE")

    tree.display()

    parent = input("\nNome do nó pai: ").strip()
    name = input("Nome do corpo celeste: ").strip()
    category = input("Categoria: ").strip()
    description = input("Descrição: ").strip()

    success, message = tree.insert(
        parent,
        name,
        category,
        description
    )

    if success:
        save_tree(tree)

    print("\n" + message)

    pause()


# Pesquisar corpo celeste
def search_body(tree):

    header("PESQUISAR CORPO CELESTE")

    name = input("Informe o nome: ").strip()

    node = tree.search(name)

    if node is None:

        print("\nCorpo celeste não encontrado.")

    else:

        print("\n" + "-" * 45)

        print(f"Nome: {node.name}")
        print(f"Categoria: {node.category}")
        print(f"Descrição: {node.description}")

        parent = node.parent.name if node.parent else "Nenhum"

        print(f"Nó pai: {parent}")
        print(f"Quantidade de filhos: {len(node.children)}")
        print(f"Profundidade: {tree.depth(node.name)}")
        print(f"Altura: {tree.height(node)}")

        print(f"É raiz: {'Sim' if node.is_root() else 'Não'}")
        print(f"É folha: {'Sim' if node.is_leaf() else 'Não'}")

        print("\nFilhos:")

        if node.children:

            for child in node.children:
                print(f" - {child}")

        else:
            print("Nenhum.")

        print("\nCaminho:")

        print(" -> ".join(tree.get_path(node.name)))

        print("-" * 45)

    pause()


# Remover corpo celeste
def remove_body(tree):

    header("REMOVER CORPO CELESTE")

    name = input("Nome do corpo celeste: ").strip()

    node = tree.search(name)

    if node is None:

        print("\nCorpo celeste não encontrado.")
        pause()
        return

    if node.is_root():

        print("\nNão é possível remover a raiz.")
        pause()
        return

    print("\nElementos que serão removidos:")

    for descendant in tree.dfs(node):
        print(f" - {descendant}")

    confirmation = input("\nConfirmar remoção? (S/N): ")

    if confirmation.strip().upper() == "S":

        success, message = tree.remove(name)

        if success:
            save_tree(tree)

        print("\n" + message)

    else:

        print("\nOperação cancelada.")

    pause()


# Editar corpo celeste
def update_body(tree):

    header("EDITAR CORPO CELESTE")

    name = input("Nome atual: ").strip()

    node = tree.search(name)

    if node is None:

        print("\nCorpo celeste não encontrado.")
        pause()
        return

    print("\nDeixe o campo vazio para manter o valor atual.")

    new_name = input(f"Nome [{node.name}]: ").strip()

    category = input(
        f"Categoria [{node.category}]: "
    ).strip()

    description = input(
        f"Descrição [{node.description}]: "
    ).strip()

    success, message = tree.update(
        name,
        new_name or node.name,
        category or node.category,
        description or node.description
    )

    if success:
        save_tree(tree)

    print("\n" + message)

    pause()


# Exibir árvore
def display_tree(tree):

    header("MAPA ASTRONÔMICO")

    tree.display()

    pause()


# Percurso DFS
def display_dfs(tree):

    header("PERCURSO EM PROFUNDIDADE - DFS")

    nodes = tree.dfs()

    for index, node in enumerate(nodes, start=1):

        print(f"{index:02d}. {node}")

    pause()


# Percurso BFS
def display_bfs(tree):

    header("PERCURSO EM LARGURA - BFS")

    nodes = tree.bfs()

    for index, node in enumerate(nodes, start=1):

        print(f"{index:02d}. {node}")

    pause()


# Estatísticas
def display_statistics(tree):

    header("ESTATÍSTICAS DA ÁRVORE")

    print(f"Raiz: {tree.root.name}")
    print(f"Total de nós: {tree.count_nodes()}")
    print(f"Altura da árvore: {tree.height()}")
    print(f"Quantidade de níveis: {tree.height() + 1}")
    print(f"Quantidade de folhas: {len(tree.get_leaves())}")

    categories = {}

    for node in tree.dfs():

        category = node.category

        categories[category] = categories.get(category, 0) + 1

    print("\nDistribuição por categoria:\n")

    for category, total in sorted(categories.items()):

        print(f"{category}: {total}")

    pause()


# Exibir folhas
def display_leaves(tree):

    header("NÓS FOLHA")

    leaves = tree.get_leaves()

    for node in leaves:

        print(f" - {node}")

    print(f"\nTotal de folhas: {len(leaves)}")

    pause()


# Pesquisar categoria
def search_category(tree):

    header("PESQUISAR POR CATEGORIA")

    category = input("Informe a categoria: ").strip()

    result = tree.search_category(category)

    if not result:

        print("\nNenhum resultado encontrado.")

    else:

        print("\nResultados:\n")

        for node in result:

            print(f" - {node.name}")

        print(f"\nTotal encontrado: {len(result)}")

    pause()


# Caminho até determinado nó
def display_path(tree):

    header("ROTA ASTRONÔMICA")

    name = input("Informe o corpo celeste de destino: ")

    path = tree.get_path(name)

    if path:

        print("\n" + " -> ".join(path))

        print(f"\nDistância hierárquica: {len(path) - 1} arestas")

    else:

        print("\nCorpo celeste não encontrado.")

    pause()


# Restaurar árvore original
def reset_tree():

    header("RESTAURAR DADOS ORIGINAIS")

    print("ATENÇÃO: os dados personalizados serão apagados.")

    confirmation = input("\nDeseja continuar? (S/N): ")

    if confirmation.strip().upper() == "S":

        tree = create_initial_tree()

        save_tree(tree)

        print("\nDados originais restaurados.")

        pause()

        return tree

    print("\nOperação cancelada.")

    pause()

    return None


# Menu principal
def menu():

    header("MENU PRINCIPAL")

    print("[01] Visualizar mapa astronômico")
    print("[02] Cadastrar corpo celeste")
    print("[03] Pesquisar corpo celeste")
    print("[04] Editar corpo celeste")
    print("[05] Remover corpo celeste")
    print("[06] Percurso em profundidade (DFS)")
    print("[07] Percurso em largura (BFS)")
    print("[08] Estatísticas da árvore")
    print("[09] Visualizar nós folha")
    print("[10] Pesquisar por categoria")
    print("[11] Caminho até um corpo celeste")
    print("[12] Restaurar dados originais")
    print("[00] Sair")

    print("\n" + "=" * 58)

    return input("Escolha uma opção: ").strip()


# Executar aplicação
def main():

    try:

        tree = load_tree()

    except (OSError, json.JSONDecodeError, KeyError,
            TypeError, ValueError) as error:

        print(f"Erro ao carregar os dados: {error}")
        print("O arquivo original não foi alterado.")
        return

    if tree is None:

        tree = create_initial_tree()

        save_tree(tree)

    while True:

        option = menu()

        if option in ("1", "01"):
            display_tree(tree)

        elif option in ("2", "02"):
            insert_body(tree)

        elif option in ("3", "03"):
            search_body(tree)

        elif option in ("4", "04"):
            update_body(tree)

        elif option in ("5", "05"):
            remove_body(tree)

        elif option in ("6", "06"):
            display_dfs(tree)

        elif option in ("7", "07"):
            display_bfs(tree)

        elif option in ("8", "08"):
            display_statistics(tree)

        elif option in ("9", "09"):
            display_leaves(tree)

        elif option == "10":
            search_category(tree)

        elif option == "11":
            display_path(tree)

        elif option == "12":

            new_tree = reset_tree()

            if new_tree is not None:
                tree = new_tree

        elif option in ("0", "00"):

            save_tree(tree)

            print("\nDados salvos com sucesso!")
            print("Obrigado por explorar o universo com AstroTree!")

            break

        else:

            print("\nOpção inválida.")

            pause()


if __name__ == "__main__":

    main()
