import math

def minimax(node, depth, is_max):
    if not isinstance(node, list):      # leaf
        return node

    if is_max:
        best = -math.inf
        for child in node:
            best = max(best, minimax(child, depth + 1, False))
        return best
    else:
        best = math.inf
        for child in node:
            best = min(best, minimax(child, depth + 1, True))
        return best


#          A
#       B     C
#      D E   F G
# leaves: H I J K L M N O
tree = [[[-1, 4], [2, 6]], [[-3, -5], [0, 7]]]

print("Optimal value:", minimax(tree, 0, True))