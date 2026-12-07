# simple_lowest_common_ancestor

Preprocess a rooted tree once, then answer lowest-common-ancestor queries in O(log n) time and O(1) extra space per query.

```python
from simple_lowest_common_ancestor import LowestCommonAncestor

# parent[v] is the parent of v, or -1 for the root.
parent = [-1, 0, 0, 1, 1, 2, 2]
lca = LowestCommonAncestor(parent)

lca.lca(3, 4)   # 1
lca.lca(3, 5)   # 0
lca.lca(5, 6)   # 2
lca.depth(6)    # 2
len(lca)        # 7
```

## Why this exists

The usual LCA recipe is Euler tour plus a sparse table on the RMQ of depths.  That is O(1) per query but the sparse table costs O(n log n) memory and the Euler tour itself is easy to get subtly wrong.  Binary lifting costs the same O(n log n) memory, is a dozen lines of loop, and the query is a single downward walk over the bit representation of the depth difference followed by a joint walk.  For the tree sizes where a hand-written LCA is worth having, the constant factor matters more than the asymptotic difference, so this library picks the simpler structure.

The tree is described by a parent array, not by adjacency lists.  That is the only representation accepted.  If you have adjacency lists, build the parent array first; the conversion is a single BFS and keeps the query path free of allocations.

## The awkward edge

The parent array must be exactly one rooted tree over node ids `0 .. n - 1`.  A missing root, two roots, an out-of-range parent, or a cycle all raise `ValueError` at construction time, not at query time.  Queries with an out-of-range node id raise `IndexError`.  There are no sentinel values: the root is the unique node whose parent is `-1`, and `lca(v, v)` is `v`.
