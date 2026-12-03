
import unittest

from avl_tree import AVLTree


class TestAVLTree(unittest.TestCase):

    def setUp(self):

        self.tree = AVLTree()

        self.tree.insert("Terra", 12742, "Planeta")
        self.tree.insert("Marte", 6779, "Planeta")
        self.tree.insert("Júpiter", 139820, "Planeta")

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

        success, _ = self.tree.insert(
            "Teste", -100, "Planeta"
        )

        self.assertFalse(success)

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

    def test_height(self):

        self.assertEqual(self.tree.height(), 1)

    def test_depth(self):

        self.assertEqual(
            self.tree.depth(6779),
            1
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
            len(self.tree.get_leaves()),
            2
        )

    def test_rotation_ll(self):

        tree = AVLTree()

        for value in [10, 20, 30]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 20)
        self.assertTrue(tree.is_balanced())

    def test_rotation_rr(self):

        tree = AVLTree()

        for value in [30, 20, 10]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 20)
        self.assertTrue(tree.is_balanced())

    def test_rotation_lr(self):

        tree = AVLTree()

        for value in [10, 30, 20]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 20)
        self.assertTrue(tree.is_balanced())

    def test_rotation_rl(self):

        tree = AVLTree()

        for value in [30, 10, 20]:

            tree.insert(str(value), value, "Teste")

        self.assertEqual(tree.root.diameter, 20)
        self.assertTrue(tree.is_balanced())

    def test_remove_leaf(self):

        success, _ = self.tree.remove(6779)

        self.assertTrue(success)
        self.assertIsNone(self.tree.search(6779))
        self.assertTrue(self.tree.is_balanced())

    def test_remove_root(self):

        success, _ = self.tree.remove(12742)

        self.assertTrue(success)
        self.assertEqual(self.tree.count_nodes(), 2)
        self.assertTrue(self.tree.is_balanced())

    def test_multiple_insertions(self):

        tree = AVLTree()

        for value in range(1, 101):

            tree.insert(str(value), value, "Teste")

            self.assertTrue(tree.is_balanced())

        self.assertEqual(tree.count_nodes(), 100)

    def test_multiple_removals(self):

        tree = AVLTree()

        for value in range(1, 31):

            tree.insert(str(value), value, "Teste")

        for value in range(1, 31):

            tree.remove(value)

            self.assertTrue(tree.is_balanced())

        self.assertIsNone(tree.root)

    def test_cycle_detection(self):

        self.tree.root.left = self.tree.root

        self.assertFalse(self.tree.is_balanced())

    def test_invalid_order(self):

        self.tree.root.left.diameter = 1

        self.assertFalse(self.tree.is_balanced())

    def test_empty_tree(self):

        tree = AVLTree()

        self.assertEqual(tree.count_nodes(), 0)
        self.assertEqual(tree.height(), -1)
        self.assertTrue(tree.is_balanced())


if __name__ == "__main__":

    unittest.main()
