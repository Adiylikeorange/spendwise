import pandas as pd
from sklearn.linear_model import LogisticRegression
import pickle

# Load dataset
data = pd.read_csv("Personal_Finance_Dataset.csv")

# Create labels (classification)
def classify(amount):
    if amount < 3000:
        return 0   # Low
    elif amount < 7000:
        return 1   # Medium
    else:
        return 2   # High

data["SpendingLevel"] = data["Amount"].apply(classify)

# Features and labels
X = data[["Amount"]]
y = data["SpendingLevel"]

# Train model
model = LogisticRegression()
model.fit(X, y)

# Save model
with open("classifier.pkl", "wb") as f:
    pickle.dump(model, f)

print("Classifier model trained and saved!")