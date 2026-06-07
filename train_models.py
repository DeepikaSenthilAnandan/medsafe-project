import os
import pickle
import numpy as np
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

# 1. Create a synthetic clinical dataset for training
np.random.seed(42)
num_samples = 1500

# Features: [Dosage_mg, Patient_Age, Prior_Liver_Issues, Prior_Kidney_Issues, Interaction_Flag]
X_data = np.hstack([
    np.random.randint(10, 1000, size=(num_samples, 1)),  # Dosage
    np.random.randint(1, 90, size=(num_samples, 1)),     # Age
    np.random.randint(0, 2, size=(num_samples, 1)),      # Liver impairment (0 or 1)
    np.random.randint(0, 2, size=(num_samples, 1)),      # Kidney impairment (0 or 1)
    np.random.randint(0, 3, size=(num_samples, 1))       # Chemical compatibility tier
])

# Define Target: Risk level category (0 = Safe, 1 = Caution, 2 = High Risk)
y_risk = []
for row in X_data:
    score = (row[0] * 0.05) + (row[1] * 0.3) + (row[2] * 20) + (row[3] * 25) + (row[4] * 15)
    if score < 45:
        y_risk.append(0)
    elif score < 75:
        y_risk.append(1)
    else:
        y_risk.append(2)

y_data = np.array(y_risk)

# Split into Train and Test sets
X_train, X_test, y_train, y_test = train_test_split(X_data, y_data, test_size=0.2, random_state=42)

# Ensure output model directory exists
os.makedirs("models", exist_ok=True)

print("⚡ Training Logistic Regression Model...")
# Fixed: Removed the deprecated multi_class parameter for scikit-learn version compatibility ✨
lr_model = LogisticRegression(max_iter=1000)
lr_model.fit(X_train, y_train)
with open("models/logistic_model.pkl", "wb") as f:
    pickle.dump(lr_model, f)

print("⚡ Training LightGBM Model...")
train_dataset = lgb.Dataset(X_train, label=y_train)
lgb_params = {
    'objective': 'multiclass',
    'num_class': 3,
    'metric': 'multi_logloss',
    'boosting_type': 'gbdt',
    'learning_rate': 0.1,
    'verbose': -1
}
lgb_model = lgb.train(lgb_params, train_dataset, num_boost_round=50)
lgb_model.save_model("models/lightgbm_model.txt")

print("✅ Both models successfully trained and serialized inside the 'models/' folder!")