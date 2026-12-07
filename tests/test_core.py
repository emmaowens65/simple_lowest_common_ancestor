import unittest

from simple_lowest_common_ancestor import LowestCommonAncestor


class TestLowestCommonAncestor(unittest.TestCase):
    def test_single_node(self):
        lca = LowestCommonAncestor([-1])
        self.assertEqual(lca.lca(0, 0), 0)
        self.assertEqual(lca.depth(0), 0)
        self.assertEqual(len(lca), 1)

    def test_chain(self):
        # 0 -> 1 -> 2 -> 3
        lca = LowestCommonAncestor([-1, 0, 1, 2])
        self.assertEqual(lca.lca(3, 2), 2)
        self.assertEqual(lca.lca(3, 1), 1)
        self.assertEqual(lca.lca(0, 3), 0)
        self.assertEqual(lca.lca(2, 2), 2)
        self.assertEqual(lca.depth(3), 3)

    def test_balanced_binary_tree(self):
        #        0
        #      /   \
        #     1     2
        #    / \   / \
        #   3   4 5   6
        parent = [-1, 0, 0, 1, 1, 2, 2]
        lca = LowestCommonAncestor(parent)
        self.assertEqual(lca.lca(3, 4), 1)
        self.assertEqual(lca.lca(3, 5), 0)
        self.assertEqual(lca.lca(5, 6), 2)
        self.assertEqual(lca.lca(3, 6), 0)
        self.assertEqual(lca.lca(4, 5), 0)
        self.assertEqual(lca.lca(1, 3), 1)

    def test_root_is_ancestor_of_everything(self):
        parent = [-1, 0, 0, 1, 1, 2, 2]
        lca = LowestCommonAncestor(parent)
        for v in range(len(parent)):
            self.assertEqual(lca.lca(0, v), 0)
            self.assertEqual(lca.lca(v, 0), 0)

    def test_asymmetric_tree(self):
        # 0 has children 1 and 2; 1 has a long chain.
        parent = [-1, 0, 0, 1, 3, 4, 5]
        lca = LowestCommonAncestor(parent)
        self.assertEqual(lca.lca(6, 2), 0)
        self.assertEqual(lca.lca(6, 1), 1)
        self.assertEqual(lca.lca(6, 5), 5)
        self.assertEqual(lca.lca(4, 6), 4)

    def test_deep_chain_does_not_recurse(self):
        n = 2000
        parent = [-1] + list(range(n - 1))
        lca = LowestCommonAncestor(parent)
        self.assertEqual(lca.lca(n - 1, n - 2), n - 2)
        self.assertEqual(lca.lca(n - 1, 0), 0)
        self.assertEqual(lca.depth(n - 1), n - 1)

    def test_invalid_parent_arrays(self):
        with self.assertRaises(ValueError):
            LowestCommonAncestor([])
        with self.assertRaises(ValueError):
            LowestCommonAncestor([0, 1])  # no root
        with self.assertRaises(ValueError):
            LowestCommonAncestor([-1, -1])  # two roots
        with self.assertRaises(ValueError):
            LowestCommonAncestor([-1, 5])  # out of range parent
        with self.assertRaises(ValueError):
            LowestCommonAncestor([1, 0])  # cycle

    def test_query_out_of_range(self):
        lca = LowestCommonAncestor([-1, 0, 0])
        with self.assertRaises(IndexError):
            lca.lca(0, 3)
        with self.assertRaises(IndexError):
            lca.lca(-1, 0)
        with self.assertRaises(IndexError):
            lca.depth(3)


if __name__ == "__main__":
    unittest.main()
