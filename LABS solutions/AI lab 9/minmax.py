
# Minimax Algorithm

def minimax(depth, node, isMaximizingPlayer, values, maxDepth):

    # Base condition: If leaf node is reached
    if depth == maxDepth:
        return values[node]

    # MAX player's turn
    if isMaximizingPlayer:
        best = float('-inf')

        for i in range(2):
            value = minimax(depth + 1, node * 2 + i,
                            False, values, maxDepth)
            best = max(best, value)

        return best

    # MIN player's turn
    else:
        best = float('inf')

        for i in range(2):
            value = minimax(depth + 1, node * 2 + i,
                            True, values, maxDepth)
            best = min(best, value)

        return best


# Leaf node values
values = [3, 5, 2, 9]

# Call minimax function
result = minimax(0, 0, True, values, 2)

print("The optimal value is:", result)
