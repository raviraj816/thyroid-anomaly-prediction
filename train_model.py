import os
import argparse
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier


def load_and_clean(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df = df.replace('?', np.nan)

    # Required target
    if 'Class' not in df.columns:
        raise ValueError("Missing required target column 'Class'")

    # Define columns based on common hypothyroid dataset schema
    binary_cols = [
        'on_thyroxine','query_on_thyroxine','on_antithyroid_medication','sick',
        'pregnant','thyroid_surgery','I131_treatment','query_hypothyroid',
        'query_hyperthyroid','lithium','goitre','tumor','hypopituitary','psych'
    ]
    for col in binary_cols:
        if col in df.columns:
            df[col] = df[col].map({'t': 1, 'f': 0})

    # Sex mapping
    if 'sex' in df.columns:
        df['sex'] = df['sex'].map({'M': 'M', 'F': 'F'})

    # Numeric columns
    numeric_cols = [c for c in ['age','TSH','T3','TT4','T4U','FTI'] if c in df.columns]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Drop rows without target
    df = df.dropna(subset=['Class']).copy()

    # Target
    df['disease'] = (df['Class'] != 'negative').astype(int)
    df = df.drop(columns=['Class'])

    return df


def train_and_save(df: pd.DataFrame, model_dir: str = 'model') -> str:
    # Input columns available
    binary_cols = [
        'on_thyroxine','query_on_thyroxine','on_antithyroid_medication','sick',
        'pregnant','thyroid_surgery','I131_treatment','query_hypothyroid',
        'query_hyperthyroid','lithium','goitre','tumor','hypopituitary','psych'
    ]
    binary_cols = [c for c in binary_cols if c in df.columns]
    numeric_cols = [c for c in ['age','TSH','T3','TT4','T4U','FTI'] if c in df.columns]
    cat_cols = [c for c in ['sex'] if c in df.columns]

    required_input_columns = numeric_cols + cat_cols + binary_cols
    if not required_input_columns:
        raise ValueError("No input features found after cleaning")

    X = df[required_input_columns]
    y = df['disease']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', Pipeline([
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler())
            ]), numeric_cols),
            ('cat', Pipeline([
                ('imputer', SimpleImputer(strategy='most_frequent')),
                ('onehot', OneHotEncoder(handle_unknown='ignore'))
            ]), cat_cols),
            ('bin', Pipeline([
                ('imputer', SimpleImputer(strategy='most_frequent'))
            ]), binary_cols)
        ]
    )

    model = Pipeline([
        ('prep', preprocessor),
        ('clf', GradientBoostingClassifier(random_state=42))
    ])

    model.fit(X_train, y_train)

    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'thyroid_model.pkl')
    meta = {
        'required_input_columns': required_input_columns,
        'numeric_columns': numeric_cols,
        'categorical_columns': cat_cols,
        'binary_columns': binary_cols,
        'classes': [0, 1]
    }
    joblib.dump({'model': model, 'meta': meta}, model_path)
    return model_path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train thyroid model and save to model/thyroid_model.pkl')
    parser.add_argument('--csv', type=str, default=None, help='Path to hypothyroid dataset CSV')
    args = parser.parse_args()

    csv_path = args.csv or os.environ.get('THYROID_CSV') or os.path.join(os.getcwd(), 'hypothyroid.csv')
    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"Dataset not found at {csv_path}. Use --csv, set THYROID_CSV, or place hypothyroid.csv in project root."
        )

    print(f"Loading dataset from: {csv_path}")
    data = load_and_clean(csv_path)
    print(f"Rows after cleaning: {len(data)}")
    out_path = train_and_save(data)
    print(f"Saved model to {out_path}")


