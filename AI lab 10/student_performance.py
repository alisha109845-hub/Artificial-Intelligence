
# ==========================================
# STUDENT PERFORMANCE - LINEAR REGRESSION
# Predicting the Final Grade (G3)
# ==========================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 1. Load dataset
df = pd.read_csv("student-mat.csv", sep=";")

print("First five rows:")
print(df.head())

# 2. Select input features and target
X = df[["G1", "G2", "studytime", "absences"]]
y = df["G3"]

# 3. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

# 4. Create and train the model
model = LinearRegression()
model.fit(X_train, y_train)

# 5. Make predictions
predictions = model.predict(X_test)

# 6. Evaluate the model
mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
rmse = np.sqrt(mse)
r2 = r2_score(y_test, predictions)

print("\nLINEAR REGRESSION RESULTS")
print("Mean Absolute Error:", round(mae, 2))
print("Mean Squared Error:", round(mse, 2))
print("Root Mean Squared Error:", round(rmse, 2))
print("R2 Score:", round(r2, 2))

# 7. Display actual and predicted grades
results = pd.DataFrame({
    "Actual Grade": y_test.values,
    "Predicted Grade": predictions
})

print("\nActual and Predicted Grades:")
print(results.head(10))

# 8. Plot actual grades against predicted grades
plt.figure(figsize=(8, 6))

plt.scatter(y_test, predictions, marker="o", label="Students")

# Perfect prediction reference line
plt.plot([0, 20], [0, 20], "r--", label="Perfect Prediction")

plt.xlabel("Actual Final Grade (G3)")
plt.ylabel("Predicted Final Grade")
plt.title("Linear Regression - Actual vs Predicted Grades")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("linear_regression_graph.png")
plt.show()

# 9. Predict grade for a new student
new_student = pd.DataFrame(
    [[12, 14, 3, 2]],
    columns=["G1", "G2", "studytime", "absences"]
)

new_grade = model.predict(new_student)

print("\nNew Student Predicted Final Grade:", round(new_grade[0], 2))

print("\nLinear Regression Completed!")
