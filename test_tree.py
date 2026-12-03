
import unittest

from tree import Tree


class TestTree(unittest.TestCase):

    def setUp(self):

        self.tree = Tree("Sol", "Estrela")

        self.tree.insert("Sol", "Terra", "Planeta")
        self.tree.insert("Sol", "Marte", "Planeta")
        self.tree.insert("Terra", "Lua", "Satélite Natural")

    def test_root(self):

        self.assertEqual(self.tree.root.name, "Sol")
        self.assertTrue(self.tree.root.is_root())

    def test_insert(self):

        success, _ = self.tree.insert(
            "Sol", "Júpiter", "Planeta"
        )

        self.assertTrue(success)
        self.assertIsNotNone(self.tree.search("Júpiter"))

    def test_duplicate(self):

        success, _ = self.tree.insert(
            "Sol", "Terra", "Planeta"
        )

        self.assertFalse(success)

    def test_invalid_parent(self):

        success, _ = self.tree.insert(
            "Inexistente", "Europa", "Satélite Natural"
        )

        self.assertFalse(success)

    def test_search(self):

        node = self.tree.search("Lua")

        self.assertEqual(node.name, "Lua")

    def test_search_not_found(self):

        self.assertIsNone(self.tree.search("Saturno"))

    def test_remove(self):

        success, _ = self.tree.remove("Terra")

        self.assertTrue(success)
        self.assertIsNone(self.tree.search("Terra"))
        self.assertIsNone(self.tree.search("Lua"))

    def test_remove_root(self):

        success, _ = self.tree.remove("Sol")

        self.assertFalse(success)

    def test_count_nodes(self):

        self.assertEqual(self.tree.count_nodes(), 4)

    def test_height(self):

        self.assertEqual(self.tree.height(), 2)

    def test_depth(self):

        self.assertEqual(self.tree.depth("Lua"), 2)

    def test_leaves(self):

        leaves = self.tree.get_leaves()

        names = [node.name for node in leaves]

        self.assertEqual(names, ["Lua", "Marte"])

    def test_path(self):

        path = self.tree.get_path("Lua")

        self.assertEqual(path, ["Sol", "Terra", "Lua"])

    def test_dfs(self):

        nodes = self.tree.dfs()

        names = [node.name for node in nodes]

        self.assertEqual(
            names,
            ["Sol", "Terra", "Lua", "Marte"]
        )

    def test_bfs(self):

        nodes = self.tree.bfs()

        names = [node.name for node in nodes]

        self.assertEqual(
            names,
            ["Sol", "Terra", "Marte", "Lua"]
        )

    def test_update(self):

        success, _ = self.tree.update(
            "Terra",
            "Planeta Terra",
            "Planeta",
            "Nosso planeta."
        )

        self.assertTrue(success)
        self.assertIsNotNone(self.tree.search("Planeta Terra"))

    def test_category(self):

        nodes = self.tree.search_category("Planeta")

        self.assertEqual(len(nodes), 2)

    def test_cycle(self):

        moon = self.tree.search("Lua")

        with self.assertRaises(ValueError):

            moon.add_child(self.tree.root)


if __name__ == "__main__":

    unittest.main()
