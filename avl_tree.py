
from collections import deque
from math import isfinite

from avl_node import AVLNode


class AVLTree:

    def __init__(self):
        self.root = None
        self.rotations = []

    # ==========================================
    # ALTURA E FATOR DE BALANCEAMENTO
    # ==========================================

    def get_height(self, node):

        if node is None:
            return 0

        return node.height

    def update_height(self, node):

        node.height = 1 + max(
            self.get_height(node.left),
            self.get_height(node.right)
        )

    def get_balance(self, node):

        if node is None:
            return 0

        return (
            self.get_height(node.left)
            - self.get_height(node.right)
        )

    # ==========================================
    # ROTAÇÕES
    # ==========================================

    def rotate_right(self, node):

        new_root = node.left
        temporary = new_root.right

        new_root.right = node
        node.left = temporary

        self.update_height(node)
        self.update_height(new_root)

        self.rotations.append({
            "type": "Rotação à direita",
            "pivot": node.name,
            "new_root": new_root.name
        })

        return new_root

    def rotate_left(self, node):

        new_root = node.right
        temporary = new_root.left

        new_root.left = node
        node.right = temporary

        self.update_height(node)
        self.update_height(new_root)

        self.rotations.append({
            "type": "Rotação à esquerda",
            "pivot": node.name,
            "new_root": new_root.name
        })

        return new_root

    # ==========================================
    # BALANCEAMENTO AUTOMÁTICO
    # ==========================================

    def balance(self, node):

        self.update_height(node)

        factor = self.get_balance(node)

        # Lado esquerdo mais pesado
        if factor > 1:

            # Caso esquerda-direita (LR)
            if self.get_balance(node.left) < 0:

                node.left = self.rotate_left(node.left)

            # Caso esquerda-esquerda (LL)
            return self.rotate_right(node)

        # Lado direito mais pesado
        if factor < -1:

            # Caso direita-esquerda (RL)
            if self.get_balance(node.right) > 0:

                node.right = self.rotate_right(node.right)

            # Caso direita-direita (RR)
            return self.rotate_left(node)

        return node

    # ==========================================
    # INSERÇÃO
    # ==========================================

    def insert(self, name, diameter, category, description=""):

        self.rotations = []

        name = name.strip()
        category = category.strip()

        if not name or not category:
            return False, "Nome e categoria são obrigatórios."

        try:
            diameter = float(diameter)

        except (ValueError, TypeError):
            return False, "Diâmetro inválido."

        if not isfinite(diameter) or diameter <= 0:
            return False, "O diâmetro deve ser positivo e finito."

        if self.search(diameter) is not None:
            return False, "Já existe um nó com esse diâmetro."

        if self.search_name(name) is not None:
            return False, "Já existe um nó com esse nome."

        new_node = AVLNode(
            name,
            diameter,
            category,
            description
        )

        self.root = self._insert(self.root, new_node)

        return True, "Corpo celeste cadastrado com sucesso."

    def _insert(self, node, new_node):

        if node is None:
            return new_node

        # Maiores ficam à esquerda
        if new_node.diameter > node.diameter:

            node.left = self._insert(
                node.left,
                new_node
            )

        # Menores ficam à direita
        elif new_node.diameter < node.diameter:

            node.right = self._insert(
                node.right,
                new_node
            )

        return self.balance(node)

    # ==========================================
    # BUSCA BINÁRIA POR DIÂMETRO
    # ==========================================

    def search(self, diameter):

        current = self.root

        while current is not None:

            if diameter == current.diameter:

                return current

            elif diameter > current.diameter:

                current = current.left

            else:

                current = current.right

        return None

    # ==========================================
    # BUSCA POR NOME
    # ==========================================

    def search_name(self, name):

        return self._search_name(self.root, name)

    def _search_name(self, node, name):

        if node is None:
            return None

        if node.name.casefold() == name.strip().casefold():
            return node

        result = self._search_name(node.left, name)

        if result is not None:
            return result

        return self._search_name(node.right, name)

    # ==========================================
    # REMOÇÃO
    # ==========================================

    def remove(self, diameter):

        self.rotations = []

        if self.search(diameter) is None:
            return False, "Corpo celeste não encontrado."

        self.root = self._remove(self.root, diameter)

        return True, "Corpo celeste removido com sucesso."

    def _remove(self, node, diameter):

        if node is None:
            return None

        if diameter > node.diameter:

            node.left = self._remove(
                node.left,
                diameter
            )

        elif diameter < node.diameter:

            node.right = self._remove(
                node.right,
                diameter
            )

        else:

            # Caso 1: sem filho esquerdo
            if node.left is None:

                return node.right

            # Caso 2: sem filho direito
            if node.right is None:

                return node.left

            # Caso 3: possui dois filhos
            successor = self._largest(node.right)

            node.name = successor.name
            node.diameter = successor.diameter
            node.category = successor.category
            node.description = successor.description

            node.right = self._remove(
                node.right,
                successor.diameter
            )

        return self.balance(node)

    def _largest(self, node):

        current = node

        while current.left is not None:

            current = current.left

        return current

    # ==========================================
    # PRÉ-ORDEM
    # Raiz -> Esquerda -> Direita
    # ==========================================

    def preorder(self):

        result = []

        def visit(node):

            if node is None:
                return

            result.append(node)

            visit(node.left)
            visit(node.right)

        visit(self.root)

        return result

    # ==========================================
    # EM ORDEM
    # Esquerda -> Raiz -> Direita
    # ==========================================

    def inorder(self):

        result = []

        def visit(node):

            if node is None:
                return

            visit(node.left)

            result.append(node)

            visit(node.right)

        visit(self.root)

        return result

    # ==========================================
    # PÓS-ORDEM
    # Esquerda -> Direita -> Raiz
    # ==========================================

    def postorder(self):

        result = []

        def visit(node):

            if node is None:
                return

            visit(node.left)
            visit(node.right)

            result.append(node)

        visit(self.root)

        return result

    # ==========================================
    # BFS - PERCURSO EM LARGURA
    # ==========================================

    def bfs(self):

        if self.root is None:
            return []

        queue = deque([self.root])
        result = []

        while queue:

            current = queue.popleft()

            result.append(current)

            if current.left is not None:
                queue.append(current.left)

            if current.right is not None:
                queue.append(current.right)

        return result

    # ==========================================
    # QUANTIDADE DE NÓS
    # ==========================================

    def count_nodes(self):

        return len(self.preorder())

    # ==========================================
    # IDENTIFICAR FOLHAS
    # ==========================================

    def get_leaves(self):

        return [
            node for node in self.preorder()
            if node.is_leaf()
        ]

    # ==========================================
    # ALTURA EM ARESTAS
    # ==========================================

    def height(self):

        return self.get_height(self.root) - 1

    # ==========================================
    # PROFUNDIDADE DE UM NÓ
    # ==========================================

    def depth(self, diameter):

        current = self.root
        depth = 0

        while current is not None:

            if diameter == current.diameter:

                return depth

            elif diameter > current.diameter:

                current = current.left

            else:

                current = current.right

            depth += 1

        return None

    # ==========================================
    # CAMINHO ATÉ UM NÓ
    # ==========================================

    def get_path(self, diameter):

        current = self.root
        path = []

        while current is not None:

            path.append(current.name)

            if diameter == current.diameter:

                return path

            elif diameter > current.diameter:

                current = current.left

            else:

                current = current.right

        return []

    # ==========================================
    # IDENTIFICAR NÓ PAI
    # ==========================================

    def get_parent(self, diameter):

        current = self.root
        parent = None

        while current is not None:

            if diameter == current.diameter:

                return parent

            parent = current

            if diameter > current.diameter:

                current = current.left

            else:

                current = current.right

        return None

    # ==========================================
    # VALIDAR ESTRUTURA AVL
    # ==========================================

    def is_balanced(self):

        visited = set()

        def validate(node, lower, upper):

            if node is None:
                return True, 0

            # Impede ciclos e nós compartilhados
            if id(node) in visited:
                return False, 0

            visited.add(id(node))

            # Valida a ordenação binária
            if not lower < node.diameter < upper:
                return False, 0

            left_valid, left_height = validate(
                node.left,
                node.diameter,
                upper
            )

            right_valid, right_height = validate(
                node.right,
                lower,
                node.diameter
            )

            actual_height = 1 + max(
                left_height,
                right_height
            )

            valid = (
                left_valid
                and right_valid
                and abs(left_height - right_height) <= 1
                and node.height == actual_height
            )

            return valid, actual_height

        valid, _ = validate(
            self.root,
            float("-inf"),
            float("inf")
        )

        return valid

    # ==========================================
    # VISUALIZAÇÃO NO TERMINAL
    # ==========================================

    def display(self):

        if self.root is None:

            print("Árvore vazia.")
            return

        self._display(self.root, "", "Raiz")

    def _display(self, node, prefix, label):

        if node is None:
            return

        print(
            prefix
            + label
            + ": "
            + str(node)
            + f" [FB: {self.get_balance(node)}]"
        )

        if node.left is not None:

            self._display(
                node.left,
                prefix + "    ",
                "E"
            )

        if node.right is not None:

            self._display(
                node.right,
                prefix + "    ",
                "D"
            )
