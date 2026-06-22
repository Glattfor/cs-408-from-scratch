# AVL Tree Cheat Sheet

## Invariant

For every node:

```text
balance_factor = height(right) - height(left)
|balance_factor| <= 1
```

## Imbalance cases and fixes

| BF of z | BF of child | Case | Fix |
|---------|-------------|------|-----|
| `+2`    | right child BF `>= 0` | RR | `left_rotate(z)` |
| `+2`    | right child BF `< 0`  | RL | `right_rotate(y)` then `left_rotate(z)` |
| `-2`    | left child BF `<= 0`  | LL | `right_rotate(z)` |
| `-2`    | left child BF `> 0`   | LR | `left_rotate(y)` then `right_rotate(z)` |

`y` is the child of `z` in the direction of the imbalance.

## Pseudocode

```python
def insert(node, key):
    if node is None: return new_node(key)
    if key < node.key: node.left = insert(node.left, key)
    elif key > node.key: node.right = insert(node.right, key)
    else: node.value = value
    return rebalance(node)

def rebalance(node):
    update_height(node)
    bf = balance_factor(node)
    if bf > 1:
        if balance_factor(node.right) < 0:
            node.right = rotate_right(node.right)
        return rotate_left(node)
    if bf < -1:
        if balance_factor(node.left) > 0:
            node.left = rotate_left(node.left)
        return rotate_right(node)
    return node
```

## Complexities

| Operation | Worst case |
|-----------|------------|
| Search    | `O(log n)` |
| Insert    | `O(log n)` |
| Delete    | `O(log n)` |
| Space     | `O(n)`     |

## Exam traps

- Recompute heights **bottom-up** after every rotation.
- A double rotation is just two single rotations; do not write a special "double rotation" function unless asked.
- The deepest imbalance is fixed first; ancestors above it usually become balanced automatically.
