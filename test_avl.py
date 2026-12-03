
import unittest

from avl_tree import BinarySearchTree


class TestBinarySearchTree(unittest.TestCase):

    def setUp(self):

        self.tree = BinarySearchTree()

        self.tree.insert("Terra", 12742, "Planeta")
        self.tree.insert("Marte", 6779, "Planeta")
        self.tree.insert("Júpiter", 139820, "Planeta")

    # ==========================================
    # INSERÇÃO
    # ==========================================

    def test_insert(self):

        success, _ = self.tree.insert(
            "Saturno", 116460, "Planeta"
        )

        self.assertTrue(success)
        self.assertEqual(self.tree.count_nodes(), 4)

    def test_binary_order(self):

        root = self.tree.root

        self.assertGreater(
            root.left.diameter,
            root.diameter
        )

        self.assertLess(
            root.right.diameter,
            root.diameter
        )

        self.assertTrue(self.tree.is_valid_bst())

    def test_duplicate_diameter(self):

        success, _ = self.tree.insert(
            "Outro", 12742, "Planeta"
        )

        self.assertFalse(success)

    def test_duplicate_name(self):

        success, _ = self.tree.insert(
            "Terra", 5000, "Planeta"
        )

        self.assertFalse(success)

    def test_invalid_diameter(self):

        for value in [-100, 0, float("inf"), float("nan")]:

            with self.subTest(diameter=value):

                success, _ = self.tree.insert(
                    "Teste", value, "Planeta"
                )

                self.assertFalse(success)

    # ==========================================
    # BUSCA
    # ==========================================

    def test_search(self):

        result = self.tree.search(12742)

        self.assertEqual(result.name, "Terra")

    def test_search_name(self):

        result = self.tree.search_name("Marte")

        self.assertEqual(result.diameter, 6779)

    def test_search_not_found(self):

        self.assertIsNone(
            self.tree.search(99999)
        )

    def test_search_name_not_found(self):

        self.assertIsNone(
            self.tree.search_name("Inexistente")
        )

    # ==========================================
    # PERCURSOS
    # ==========================================

    def test_preorder(self):

        result = [
            node.name
            for node in self.tree.preorder()
        ]

        self.assertEqual(
            result,
            ["Terra", "Júpiter", "Marte"]
        )

    def test_inorder(self):

        result = [
            node.diameter
            for node in self.tree.inorder()
        ]

        self.assertEqual(
            result,
            [139820, 12742, 6779]
        )

    def test_postorder(self):

        result = [
            node.name
            for node in self.tree.postorder()
        ]

        self.assertEqual(
            result,
            ["Júpiter", "Marte", "Terra"]
        )

    def test_bfs(self):

        result = [
            node.name
            for node in self.tree.bfs()
        ]

        self.assertEqual(
            result,
            ["Terra", "Júpiter", "Marte"]
        )

    # ==========================================
    # ALTURA, PROFUNDIDADE E CAMINHOS
    # ==========================================

    def test_height(self):

        self.assertEqual(
            self.tree.height(), 1
        )

    def test_depth(self):

        self.assertEqual(
            self.tree.depth(6779), 1
        )

    def test_parent(self):

        parent = self.tree.get_parent(6779)

        self.assertEqual(parent.name, "Terra")

    def test_path(self):

        self.assertEqual(
            self.tree.get_path(6779),
            ["Terra", "Marte"]
        )

    def test_leaves(self):

        self.assertEqual(
            len(self.tree.get_leaves()), 2
        )

    # ==========================================
    # INSERÇÃO SEM ROTAÇÕES AUTOMÁTICAS
    # ==========================================

    def test_left_unbalanced_tree(self):

        tree = BinarySearchTree()

        for value in [10, 20, 30]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 10)

        self.assertEqual(
            tree.root.left.diameter, 20
        )

        self.assertEqual(
            tree.root.left.left.diameter, 30
        )

        self.assertTrue(tree.is_valid_bst())

        self.assertFalse(tree.is_balanced())

    def test_right_unbalanced_tree(self):

        tree = BinarySearchTree()

        for value in [30, 20, 10]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 30)

        self.assertEqual(
            tree.root.right.diameter, 20
        )

        self.assertEqual(
            tree.root.right.right.diameter, 10
        )

        self.assertTrue(tree.is_valid_bst())

        self.assertFalse(tree.is_balanced())

    def test_no_automatic_rotation(self):

        tree = BinarySearchTree()

        for value in [10, 30, 20]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 10)

        self.assertEqual(
            tree.root.left.diameter, 30
        )

        self.assertEqual(
            tree.root.left.right.diameter, 20
        )

        self.assertTrue(tree.is_valid_bst())

    # ==========================================
    # REMOÇÃO
    # ==========================================

    def test_remove_leaf(self):

        success, _ = self.tree.remove(6779)

        self.assertTrue(success)

        self.assertIsNone(
            self.tree.search(6779)
        )

        self.assertTrue(self.tree.is_valid_bst())

    def test_remove_node_with_one_child(self):

        self.tree.insert(
            "Saturno", 116460, "Planeta"
        )

        success, _ = self.tree.remove(139820)

        self.assertTrue(success)

        self.assertIsNone(
            self.tree.search(139820)
        )

        self.assertEqual(
            self.tree.root.left.name, "Saturno"
        )

        self.assertTrue(self.tree.is_valid_bst())

    def test_remove_root_with_two_children(self):

        success, _ = self.tree.remove(12742)

        self.assertTrue(success)

        self.assertEqual(
            self.tree.count_nodes(), 2
        )

        self.assertIsNone(
            self.tree.search(12742)
        )

        self.assertTrue(self.tree.is_valid_bst())

    def test_remove_not_found(self):

        success, _ = self.tree.remove(99999)

        self.assertFalse(success)

        self.assertEqual(
            self.tree.count_nodes(), 3
        )

    # ==========================================
    # MÚLTIPLAS OPERAÇÕES
    # ==========================================

    def test_multiple_insertions(self):

        tree = BinarySearchTree()

        for value in range(1, 101):

            success, _ = tree.insert(
                str(value), value, "Teste"
            )

            self.assertTrue(success)

            self.assertTrue(tree.is_valid_bst())

        self.assertEqual(tree.count_nodes(), 100)

        self.assertEqual(tree.height(), 99)

        self.assertFalse(tree.is_balanced())

        self.assertEqual(tree.root.diameter, 1)

    def test_multiple_removals(self):

        tree = BinarySearchTree()

        for value in range(1, 31):

            tree.insert(str(value), value, "Teste")

        for value in range(1, 31):

            success, _ = tree.remove(value)

            self.assertTrue(success)

            self.assertTrue(tree.is_valid_bst())

        self.assertIsNone(tree.root)

    # ==========================================
    # VALIDAÇÃO DA ESTRUTURA
    # ==========================================

    def test_cycle_detection(self):

        self.tree.root.left = self.tree.root

        self.assertFalse(
            self.tree.is_valid_bst()
        )

    def test_shared_node(self):

        self.tree.root.right = self.tree.root.left

        self.assertFalse(
            self.tree.is_valid_bst()
        )

    def test_invalid_order(self):

        self.tree.root.left.diameter = 1

        self.assertFalse(
            self.tree.is_valid_bst()
        )

    def test_invalid_subtree_order(self):

        self.tree.insert(
            "Saturno", 116460, "Planeta"
        )

        self.tree.root.left.right.diameter = 100

        self.assertFalse(
            self.tree.is_valid_bst()
        )

    def test_empty_tree(self):

        tree = BinarySearchTree()

        self.assertEqual(tree.count_nodes(), 0)

        self.assertEqual(tree.height(), -1)

        self.assertTrue(tree.is_valid_bst())

        self.assertTrue(tree.is_balanced())


if __name__ == "__main__":

    unittest.main()
