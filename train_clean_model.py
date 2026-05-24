import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def main():
    print("Loading dataset...")
    # Read the dataset from the parent directory or current directory
    dataset_path = "dataset_combined.xlsx"
    if not os.path.exists(dataset_path):
        dataset_path = "../dataset_combined.xlsx"
        
    df = pd.read_excel(dataset_path)
    print("Dataset Shape:", df.shape)
    
    TARGET_COLUMN = "Outcome"
    # Drop Name to prevent data leakage. Keep other columns.
    X = df.drop(columns=[TARGET_COLUMN, "Name"])
    y = df[TARGET_COLUMN]

    print("Features used:", X.columns.tolist())

    numeric_features = X.select_dtypes(include=["int64", "float64"]).columns
    categorical_features = X.select_dtypes(include=["object"]).columns

    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features)
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, 
        stratify=y if len(y.unique()) < 50 else None
    )

    model = RandomForestClassifier(
        n_estimators=100, # Reduced to 100 for faster training
        random_state=42,
        class_weight="balanced",
        max_depth=10 # Limit depth to prevent massive overfitting
    )

    clf = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    print("Training model...")
    clf.fit(X_train, y_train)
    print("Model training completed!")

    y_pred = clf.predict(X_test)
    print("Accuracy:", accuracy_score(y_test, y_pred))
    print("\nClassification Report:\n")
    print(classification_report(y_test, y_pred))

    joblib.dump(clf, "scholarship_model.pkl")
    print("Clean model saved successfully to scholarship_model.pkl!")

if __name__ == "__main__":
    main()
