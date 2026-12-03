
class Node:

    def __init__(self, name, category, description=""):
        self.name = name
        self.category = category
        self.description = description
        self.parent = None
        self.children = []

    def add_child(self, child):
        if child.parent is not None:
            raise ValueError("O nó já possui um pai.")

        current = self

        while current is not None:
            if current is child:
                raise ValueError("Não é permitido criar ciclos.")

            current = current.parent

        child.parent = self
        self.children.append(child)

    def remove_child(self, child):
        if child in self.children:
            self.children.remove(child)
            child.parent = None
            return True

        return False

    def is_leaf(self):
        return len(self.children) == 0

    def is_root(self):
        return self.parent is None

    def __str__(self):
        return f"{self.name} ({self.category})"
