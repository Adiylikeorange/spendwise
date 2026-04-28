import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

# Load dataset
data = pd.read_csv("Personal_Finance_Dataset.csv")

# Convert data (example: using index as months)
data["Month"] = range(1, len(data)+1)

X = data[["Month"]]      # Input
y = data["Amount"]       # Output

# Train model
model = LinearRegression()
model.fit(X, y)

# Save model
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model trained and saved!")