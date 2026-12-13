
# Alpha-Beta Pruning Algorithm

def alphabeta(depth, node, isMaximizingPlayer,
              values, alpha, beta, maxDepth):

    # Base condition: Leaf node reached
    if depth == maxDepth:
        return values[node]

    # MAX player's turn
    if isMaximizingPlayer:
        best = float('-inf')

        for i in range(2):
            value = alphabeta(depth + 1, node * 2 + i,
                              False, values, alpha, beta, maxDepth)

            best = max(best, value)
            alpha = max(alpha, best)

            # Pruning condition
            if beta <= alpha:
                break

        return best

    # MIN player's turn
    else:
        best = float('inf')

        for i in range(2):
            value = alphabeta(depth + 1, node * 2 + i,
                              True, values, alpha, beta, maxDepth)

            best = min(best, value)
            beta = min(beta, best)

            # Pruning condition
            if beta <= alpha:
                break

        return best


# Leaf node values
values = [3, 5, 6, 9, 1, 2, 0, -1]

# Initial values of alpha and beta
alpha = float('-inf')
beta = float('inf')

# Call Alpha-Beta function
result = alphabeta(0, 0, True, values,
                   alpha, beta, 3)

print("The optimal value is:", result)
