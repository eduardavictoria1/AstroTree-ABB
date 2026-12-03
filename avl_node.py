
class AVLNode:

    def __init__(self, name, diameter, category, description=""):

        self.name = name
        self.diameter = diameter
        self.category = category
        self.description = description

        self.left = None
        self.right = None

        self.height = 1

    def is_leaf(self):

        return self.left is None and self.right is None

    def __str__(self):

        return f"{self.name} ({self.diameter} km)"
