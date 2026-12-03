
from collections import deque
from node import Node


class Tree:

    def __init__(self, name, category, description=""):
        self.root = Node(name, category, description)

    # Busca em profundidade - DFS
    def search(self, name, node=None):

        if node is None:
            node = self.root

        if node.name.casefold() == name.strip().casefold():
            return node

        for child in node.children:

            result = self.search(name, child)

            if result is not None:
                return result

        return None

    # Inserir um novo nó
    def insert(self, parent_name, name, category, description=""):

        name = name.strip()
        category = category.strip()

        if not name or not category:
            return False, "Nome e categoria são obrigatórios."

        if self.search(name) is not None:
            return False, "Já existe um corpo celeste com esse nome."

        parent = self.search(parent_name)

        if parent is None:
            return False, "Corpo celeste pai não encontrado."

        new_node = Node(name, category, description)

        parent.add_child(new_node)

        return True, "Corpo celeste cadastrado com sucesso!"

    def remove(self, name):

        node = self.search(name)

        if node is None:
            return False, "Corpo celeste não encontrado."

        if node is self.root:
            return False, "Não é possível remover a raiz."

        node.parent.remove_child(node)

        return True, "Nó e seus descendentes removidos!"

    def update(self, name, new_name, category, description):

        node = self.search(name)

        if node is None:
            return False, "Corpo celeste não encontrado."

        new_name = new_name.strip() or node.name

        existing = self.search(new_name)

        if existing is not None and existing is not node:
            return False, "Já existe um nó com esse nome."

        node.name = new_name
        node.category = category.strip() or node.category
        node.description = description

        return True, "Informações atualizadas!"

    # Percurso em profundidade - DFS
    def dfs(self, node=None):

        if node is None:
            node = self.root

        result = [node]

        for child in node.children:
            result.extend(self.dfs(child))

        return result

    # Percurso em largura - BFS
    def bfs(self):

        queue = deque([self.root])
        result = []

        while queue:

            current = queue.popleft()

            result.append(current)

            for child in current.children:
                queue.append(child)

        return result

    # Contar todos os nós
    def count_nodes(self, node=None):

        if node is None:
            node = self.root

        total = 1

        for child in node.children:
            total += self.count_nodes(child)

        return total

    # Encontrar todos os nós folha
    def get_leaves(self, node=None):

        if node is None:
            node = self.root

        if node.is_leaf():
            return [node]

        leaves = []

        for child in node.children:
            leaves.extend(self.get_leaves(child))

        return leaves

    # Calcular altura
    def height(self, node=None):

        if node is None:
            node = self.root

        if node.is_leaf():
            return 0

        return 1 + max(
            self.height(child)
            for child in node.children
        )

    # Calcular profundidade
    def depth(self, name):

        node = self.search(name)

        if node is None:
            return None

        depth = 0

        while node.parent is not None:

            depth += 1
            node = node.parent

        return depth

    # Caminho da raiz até o nó
    def get_path(self, name):

        node = self.search(name)

        if node is None:
            return []

        path = []

        while node is not None:

            path.append(node.name)
            node = node.parent

        path.reverse()

        return path

    # Pesquisar por categoria
    def search_category(self, category):

        return [
            node for node in self.dfs()
            if node.category.casefold() == category.strip().casefold()
        ]

    # Exibir a árvore
    def display(self):

        print(self.root)

        for index, child in enumerate(self.root.children):

            is_last = index == len(self.root.children) - 1

            self._display_node(child, "", is_last)

    def _display_node(self, node, prefix, is_last):

        connector = "└── " if is_last else "├── "

        print(prefix + connector + str(node))

        new_prefix = prefix + ("    " if is_last else "│   ")

        for index, child in enumerate(node.children):

            last_child = index == len(node.children) - 1

            self._display_node(child, new_prefix, last_child)
