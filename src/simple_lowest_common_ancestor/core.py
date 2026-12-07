"""Lowest common ancestor queries on a static rooted tree.

The tree is preprocessed with a binary-lifting table so that each query runs in
O(log n) time and O(1) extra space.  The class is intentionally small: build it
once from a parent array, then ask as many queries as you like.

Root convention: the root is the unique node with parent ``-1``.  The parent
array is indexed by node id, so node ids must be ``0 .. n - 1``.  This is the
only representation the class accepts; converting from adjacency lists is the
caller's job, which keeps the query path allocation-free and predictable.
"""

from __future__ import annotations

from typing import List, Sequence


class LowestCommonAncestor:
    """Preprocess a rooted tree for O(log n) lowest-common-ancestor queries.

    Parameters
    ----------
    parent:
        Sequence of length ``n``.  ``parent[v]`` is the parent of node ``v``,
        or ``-1`` if ``v`` is the root.  Exactly one entry must be ``-1``.

    Raises
    ------
    ValueError
        If the parent array is empty, contains an out-of-range id, contains a
        cycle, or does not have exactly one root.
    """

    __slots__ = ("_parent", "_depth", "_up", "_log", "_n")

    def __init__(self, parent: Sequence[int]) -> None:
        n = len(parent)
        if n == 0:
            raise ValueError("parent array must not be empty")
        if any(not isinstance(p, int) for p in parent):
            raise ValueError("parent array must contain only integers")

        roots = [v for v, p in enumerate(parent) if p == -1]
        if len(roots) != 1:
            raise ValueError(
                f"parent array must have exactly one root, found {len(roots)}"
            )
        for v, p in enumerate(parent):
            if p != -1 and not (0 <= p < n):
                raise ValueError(f"parent of node {v} is out of range: {p}")

        # Detect cycles by walking each node up to the root.  The tree is small
        # enough that the naive walk is fine, and it gives a precise error.
        root = roots[0]
        seen = [False] * n
        for start in range(n):
            path: List[int] = []
            v = start
            while v != -1 and not seen[v]:
                seen[v] = True
                path.append(v)
                v = parent[v]
            if v != -1 and v not in path:
                # v was already visited on a different path, so this chain is
                # fine; only a back-edge into the current path is a cycle.
                continue
            if v != -1 and v in path:
                raise ValueError(f"cycle detected involving node {v}")

        self._n = n
        self._parent = list(parent)

        # Iterative DFS to compute depth without recursion limits.  The order is
        # the reverse of a topological order of the parent relation.
        children: List[List[int]] = [[] for _ in range(n)]
        for v, p in enumerate(parent):
            if p != -1:
                children[p].append(v)

        depth = [0] * n
        stack = [root]
        while stack:
            v = stack.pop()
            for c in children[v]:
                depth[c] = depth[v] + 1
                stack.append(c)
        self._depth = depth

        # Binary lifting table.  _up[k][v] is the 2**k-th ancestor of v, with
        # -1 meaning "above the root".  The floor-log table lets lift() and the
        # query loop skip levels without a math.log call per query.
        log = max(1, n.bit_length())
        up: List[List[int]] = [[-1] * n for _ in range(log)]
        up[0] = list(parent)
        for k in range(1, log):
            prev = up[k - 1]
            cur = up[k]
            for v in range(n):
                mid = prev[v]
                cur[v] = -1 if mid == -1 else prev[mid]
        self._up = up
        self._log = log

    def lca(self, a: int, b: int) -> int:
        """Return the lowest common ancestor of nodes ``a`` and ``b``.

        Raises ``IndexError`` if either id is outside ``0 .. n - 1``.
        """
        n = self._n
        if not (0 <= a < n):
            raise IndexError(f"node id out of range: {a}")
        if not (0 <= b < n):
            raise IndexError(f"node id out of range: {b}")

        # Lift the deeper node to the depth of the shallower one.
        if self._depth[a] < self._depth[b]:
            a, b = b, a
        diff = self._depth[a] - self._depth[b]
        k = 0
        while diff:
            if diff & 1:
                a = self._up[k][a]
            diff >>= 1
            k += 1

        if a == b:
            return a

        # Walk both nodes up together, looking for the highest pair that is
        # still different.  The next step up from there is the LCA.
        for k in range(self._log - 1, -1, -1):
            if self._up[k][a] != self._up[k][b]:
                a = self._up[k][a]
                b = self._up[k][b]
        return self._parent[a]

    def depth(self, v: int) -> int:
        """Return the depth of node ``v`` (root has depth 0)."""
        if not (0 <= v < self._n):
            raise IndexError(f"node id out of range: {v}")
        return self._depth[v]

    def __len__(self) -> int:
        return self._n
