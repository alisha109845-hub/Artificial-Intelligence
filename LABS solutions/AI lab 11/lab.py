import copy
import math
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 0. Helper & Data Loading Setup (with fallback if standalone)
# ---------------------------------------------------------
try:
    from utils import load_data, map_feature, plot_data, plot_decision_boundary
    HAS_LAB_UTILS = True
except ImportError:
    HAS_LAB_UTILS = False

    def load_data(filename):
        data = np.loadtxt(filename, delimiter=",")
        return data[:, :-1], data[:, -1]

    def map_feature(X1, X2, degree=6):
        X1 = np.atleast_1d(X1)
        X2 = np.atleast_1d(X2)
        out = []
        # Matches the 27 polynomial features (degree 1..6, excluding the constant 1)
        for i in range(1, degree + 1):
            for j in range(i + 1):
                out.append((X1 ** (i - j)) * (X2 ** j))
        return np.stack(out, axis=1)

    def plot_data(X, y, pos_label="y=1", neg_label="y=0"):
        pos = y == 1
        neg = y == 0
        plt.plot(X[pos, 0], X[pos, 1], "k+", label=pos_label)
        plt.plot(X[neg, 0], X[neg, 1], "yo", label=neg_label)

    def plot_decision_boundary(w, b, X, y):
        if X.shape[1] == 2:
            plot_data(X, y)
            x_vals = np.array([np.min(X[:, 0]) - 2, np.max(X[:, 0]) + 2])
            if abs(w[1]) > 1e-12:
                y_vals = -(w[0] * x_vals + b) / w[1]
                plt.plot(x_vals, y_vals, "b-", label="Decision boundary")
        else:
            # Plot original 2D points (assumes X[:, 0] and X[:, 1] are the first two mapped features)
            plot_data(X[:, :2], y)
            u = np.linspace(-1.0, 1.5, 100)
            v = np.linspace(-1.0, 1.5, 100)
            z = np.zeros((len(u), len(v)))
            for i in range(len(u)):
                for j in range(len(v)):
                    mapped = map_feature(np.array([u[i]]), np.array([v[j]]))[0]
                    z[i, j] = np.dot(mapped, w) + b
            z = z.T
            plt.contour(u, v, z, levels=[0], linewidths=2, colors="g")


def _generate_fallback_admission_data(m=100, seed=42):
    rng = np.random.default_rng(seed)
    X = rng.uniform(30, 100, size=(m, 2))
    y = ((X[:, 0] + X[:, 1]) >= 125).astype(float)
    return X, y


def _generate_fallback_microchip_data(m=118, seed=42):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-0.85, 1.1, size=(m, 2))
    radius_sq = X[:, 0] ** 2 + X[:, 1] ** 2
    y = (radius_sq < 0.55).astype(float)
    return X, y


# ---------------------------------------------------------
# 1. Core Logistic Regression Functions
# ---------------------------------------------------------
def sigmoid(z):
    """Compute the sigmoid of z (scalar or numpy array)."""
    z_arr = np.asarray(z, dtype=float)
    # Clip to prevent overflow in exp(-z) for very negative z
    z_clipped = np.clip(z_arr, -500, 500)
    g = 1.0 / (1.0 + np.exp(-z_clipped))
    return float(g) if np.ndim(z) == 0 else g


def compute_cost(X, y, w, b, *argv):
    """Compute logistic regression cost over all examples."""
    m, n = X.shape
    z = np.dot(X, w) + b
    f_wb = sigmoid(z)
    eps = 1e-15
    f_wb = np.clip(f_wb, eps, 1.0 - eps)
    loss = -y * np.log(f_wb) - (1.0 - y) * np.log(1.0 - f_wb)
    total_cost = np.sum(loss) / m
    return total_cost


def compute_gradient(X, y, w, b, *argv):
    """Compute gradient of cost w.r.t. w and b."""
    m, n = X.shape
    z = np.dot(X, w) + b
    f_wb = sigmoid(z)
    err = f_wb - y
    dj_dw = np.dot(X.T, err) / m
    dj_db = np.sum(err) / m
    return dj_db, dj_dw


def gradient_descent(X, y, w_in, b_in, cost_function, gradient_function, alpha, num_iters, lambda_):
    """Perform batch gradient descent to learn w and b."""
    w = copy.deepcopy(w_in)
    b = b_in
    J_history = []
    w_history = []

    print_interval = max(1, math.ceil(num_iters / 10))
    for i in range(num_iters):
        dj_db, dj_dw = gradient_function(X, y, w, b, lambda_)
        w = w - alpha * dj_dw
        b = b - alpha * dj_db

        if i < 100000:
            cost = cost_function(X, y, w, b, lambda_)
            J_history.append(cost)

        if i % print_interval == 0 or i == (num_iters - 1):
            w_history.append(copy.deepcopy(w))
            print(f"Iteration {i:4d}: Cost {float(J_history[-1]):8.4f}")

    return w, b, J_history, w_history


def predict(X, w, b):
    """Predict whether the label is 0 or 1 using threshold 0.5."""
    z = np.dot(X, w) + b
    f_wb = sigmoid(z)
    p = (f_wb >= 0.5).astype(int)
    return p


# ---------------------------------------------------------
# 2. Regularized Logistic Regression Functions
# ---------------------------------------------------------
def compute_cost_reg(X, y, w, b, lambda_=1.0):
    """Compute cost over all examples with L2 regularization."""
    m, n = X.shape
    cost_without_reg = compute_cost(X, y, w, b)
    reg_cost = (lambda_ / (2.0 * m)) * np.sum(np.square(w))
    return cost_without_reg + reg_cost


def compute_gradient_reg(X, y, w, b, lambda_=1.0):
    """Compute gradient for logistic regression with L2 regularization."""
    m, n = X.shape
    dj_db, dj_dw = compute_gradient(X, y, w, b)
    dj_dw = dj_dw + (lambda_ / m) * w
    return dj_db, dj_dw


# ---------------------------------------------------------
# 3. Run Part 2: University Admission (Logistic Regression)
# ---------------------------------------------------------
def run_part_2():
    print("\n=== Part 2: Logistic Regression (University Admissions) ===")
    try:
        X_train, y_train = load_data("data/ex2data1.txt")
    except Exception:
        print("Note: 'data/ex2data1.txt' not found; using synthetic fallback data.")
        X_train, y_train = _generate_fallback_admission_data()

    print("First five elements in X_train:\n", X_train[:5])
    print("First five elements in y_train:\n", y_train[:5])
    print(f"Shapes -> X_train: {X_train.shape}, y_train: {y_train.shape}, m = {len(y_train)}")

    # Quick unit sanity checks
    m, n = X_train.shape
    print("sigmoid(0) =", sigmoid(0))
    print("sigmoid([-1, 0, 1, 2]) =", sigmoid(np.array([-1, 0, 1, 2])))
    print("Cost at zeros:", f"{compute_cost(X_train, y_train, np.zeros(n), 0.0):.3f}")
    print("Cost at test w, b:", f"{compute_cost(X_train, y_train, np.array([0.2, 0.2]), -24.0):.3f}")

    dj_db_0, dj_dw_0 = compute_gradient(X_train, y_train, np.zeros(n), 0.0)
    print("dj_db at zeros:", dj_db_0)
    print("dj_dw at zeros:", dj_dw_0.tolist())

    dj_db_t, dj_dw_t = compute_gradient(X_train, y_train, np.array([0.2, -0.5]), -24.0)
    print("dj_db at test w, b:", dj_db_t)
    print("dj_dw at test w, b:", dj_dw_t.tolist())

    # Gradient descent
    np.random.seed(1)
    initial_w = 0.01 * (np.random.rand(2) - 0.5)
    initial_b = -8.0
    iterations = 10000
    alpha = 0.001

    w, b, _, _ = gradient_descent(
        X_train, y_train, initial_w, initial_b,
        compute_cost, compute_gradient, alpha, iterations, 0.0
    )

    # Plot data & decision boundary
    plt.figure()
    plot_data(X_train, y_train, pos_label="Admitted", neg_label="Not admitted")
    plt.ylabel("Exam 2 score")
    plt.xlabel("Exam 1 score")
    plt.legend(loc="upper right")
    plt.title("Exam Scores")
    plt.show()

    plt.figure()
    plot_decision_boundary(w, b, X_train, y_train)
    plt.ylabel("Exam 2 score")
    plt.xlabel("Exam 1 score")
    plt.legend(loc="upper right")
    plt.title("Logistic Regression Decision Boundary")
    plt.show()

    # Predict & accuracy
    p = predict(X_train, w, b)
    print(f"Train Accuracy: {np.mean(p == y_train) * 100:.6f}%")


# ---------------------------------------------------------
# 4. Run Part 3: Microchip QA (Regularized Logistic Regression)
# ---------------------------------------------------------
def run_part_3():
    print("\n=== Part 3: Regularized Logistic Regression (Microchip QA) ===")
    try:
        X_train, y_train = load_data("data/ex2data2.txt")
    except Exception:
        print("Note: 'data/ex2data2.txt' not found; using synthetic fallback data.")
        X_train, y_train = _generate_fallback_microchip_data()

    print("X_train[:5]:\n", X_train[:5])
    print("y_train[:5]:\n", y_train[:5])
    print(f"Shapes -> X_train: {X_train.shape}, y_train: {y_train.shape}, m = {len(y_train)}")

    plt.figure()
    plot_data(X_train, y_train, pos_label="Accepted", neg_label="Rejected")
    plt.ylabel("Microchip Test 2")
    plt.xlabel("Microchip Test 1")
    plt.legend(loc="upper right")
    plt.title("Microchip Test Results")
    plt.show()

    X_mapped = map_feature(X_train[:, 0], X_train[:, 1])
    print("Original shape of data:", X_train.shape)
    print("Shape after feature mapping:", X_mapped.shape)

    # Check regularized cost & gradient
    np.random.seed(1)
    test_w = np.random.rand(X_mapped.shape[1])
    test_b = 0.5
    lambda_test = 0.5
    reg_cost_val = compute_cost_reg(X_mapped, y_train, test_w, test_b, lambda_test)
    print("Regularized cost:", reg_cost_val)

    np.random.seed(1)
    test_w_g = np.random.rand(X_mapped.shape[1])
    dj_db_r, dj_dw_r = compute_gradient_reg(X_mapped, y_train, test_w_g, 0.5, 0.5)
    print("dj_db (reg):", dj_db_r)
    print("First few elements of regularized dj_dw:", dj_dw_r[:4].tolist())

    # Train regularized model
    np.random.seed(1)
    initial_w = np.random.rand(X_mapped.shape[1]) - 0.5
    initial_b = 1.0
    lambda_ = 0.01
    iterations = 10000
    alpha = 0.01

    w, b, _, _ = gradient_descent(
        X_mapped, y_train, initial_w, initial_b,
        compute_cost_reg, compute_gradient_reg, alpha, iterations, lambda_
    )

    plt.figure()
    plot_decision_boundary(w, b, X_mapped, y_train)
    plt.ylabel("Microchip Test 2")
    plt.xlabel("Microchip Test 1")
    plt.legend(loc="upper right")
    plt.title(f"Regularized Decision Boundary (lambda={lambda_})")
    plt.show()

    p = predict(X_mapped, w, b)
    print(f"Train Accuracy: {np.mean(p == y_train) * 100:.6f}%")


if __name__ == "__main__":
    run_part_2()
    run_part_3()