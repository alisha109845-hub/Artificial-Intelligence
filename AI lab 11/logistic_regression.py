
# ==========================================
# STUDENT PERFORMANCE - LOGISTIC REGRESSION
# Predicting Pass or Fail
# Curved Decision Boundary Graph
# ==========================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

# 1. Load dataset
df = pd.read_csv("student-mat.csv", sep=";")

print("First five rows:")
print(df.head())

# 2. Select two features for the 2D graph
X = df[["G1", "G2"]]

# 3. Create Pass/Fail target
# 1 = Pass, 0 = Fail
y = (df["G3"] >= 10).astype(int)

print("\nPass/Fail Distribution:")
print(y.value_counts())

# 4. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 5. Create Logistic Regression model
# Polynomial features allow a curved decision boundary
model = make_pipeline(
    PolynomialFeatures(degree=2, include_bias=False),
    StandardScaler(),
    LogisticRegression(max_iter=2000)
)

# 6. Train the model
model.fit(X_train, y_train)

# 7. Make predictions
predictions = model.predict(X_test)

# 8. Evaluate the model
accuracy = accuracy_score(y_test, predictions)

print("\nLOGISTIC REGRESSION RESULTS")
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["Fail", "Pass"],
    zero_division=0
))

# 9. Plot the original data points
plt.figure(figsize=(9, 7))

# Separate students into Pass and Fail groups
fail = y == 0
passed = y == 1

# Fail students: yellow circles
plt.scatter(
    X.loc[fail, "G1"],
    X.loc[fail, "G2"],
    color="yellow",
    edgecolors="black",
    marker="o",
    label="Fail",
    s=60
)

# Pass students: black plus markers
plt.scatter(
    X.loc[passed, "G1"],
    X.loc[passed, "G2"],
    color="black",
    marker="+",
    label="Pass",
    s=70
)

# 10. Create a grid for drawing the decision boundary
x1_min = X["G1"].min() - 1
x1_max = X["G1"].max() + 1

x2_min = X["G2"].min() - 1
x2_max = X["G2"].max() + 1

x1_values = np.linspace(x1_min, x1_max, 200)
x2_values = np.linspace(x2_min, x2_max, 200)

xx, yy = np.meshgrid(x1_values, x2_values)

# Convert grid points into a DataFrame
grid = pd.DataFrame({
    "G1": xx.ravel(),
    "G2": yy.ravel()
})

# Predict probability of passing at every grid point
probabilities = model.predict_proba(grid)[:, 1]

# Reshape probabilities to match the grid
probabilities = probabilities.reshape(xx.shape)

# 11. Draw the curved decision boundary
plt.contour(
    xx,
    yy,
    probabilities,
    levels=[0.5],
    colors="green",
    linewidths=2
)

# 12. Graph labels and title
plt.xlabel("First Period Grade (G1)")
plt.ylabel("Second Period Grade (G2)")

plt.title("Logistic Regression - Pass/Fail Decision Boundary")

plt.legend(loc="upper left")
plt.grid(True)
plt.tight_layout()

plt.savefig("logistic_regression_graph.png")
plt.show()

# 13. Predict result for a new student
new_student = pd.DataFrame(
    [[12, 14]],
    columns=["G1", "G2"]
)

result = model.predict(new_student)
probability = model.predict_proba(new_student)

print("\nNEW STUDENT PREDICTION")

if result[0] == 1:
    print("Predicted Result: PASS")
else:
    print("Predicted Result: FAIL")

print(
    "Probability of Passing:",
    round(probability[0][1] * 100, 2),
    "%"
)

print("\nLogistic Regression Completed!")
