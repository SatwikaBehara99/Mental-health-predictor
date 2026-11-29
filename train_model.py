"""Train and evaluate the Mental Health Emotion Detector ML pipeline."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    log_loss,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import FeatureUnion
from sklearn.preprocessing import LabelEncoder

from ml.preprocess import preprocess_text

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "mental-health.csv"
METRICS_PATH = BASE_DIR / "model_metrics.json"


def load_clean_dataset(csv_path: Path = DATA_PATH) -> pd.DataFrame:
    """Load dataset, drop missing labels/text, normalize whitespace, and deduplicate."""
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=["text", "label"]).copy()
    df["text"] = df["text"].astype(str).str.strip()
    df["label"] = df["label"].astype(str).str.strip().str.lower()
    df = df[(df["text"] != "") & (df["label"] != "")]

    # Deduplicate on lowercased raw text to prevent train/validation leakage
    df["_norm"] = df["text"].str.lower().str.replace(r"\s+", " ", regex=True)
    df = df.drop_duplicates(subset=["_norm"]).drop(columns=["_norm"]).reset_index(drop=True)

    df["model_text"] = df["text"].apply(lambda t: preprocess_text(t).model_text)
    df = df[df["model_text"].str.strip() != ""].reset_index(drop=True)
    return df


def build_vectorizer() -> FeatureUnion:
    """Create a hybrid word (1-2 gram) + character (3-5 gram) TF-IDF vectorizer."""
    return FeatureUnion(
        [
            (
                "word",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    sublinear_tf=True,
                    min_df=1,
                    max_features=8000,
                    token_pattern=r"(?u)\b\w+\b",
                ),
            ),
            (
                "char",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    sublinear_tf=True,
                    min_df=2,
                    max_features=10000,
                ),
            ),
        ]
    )


def train_and_evaluate(csv_path: Path = DATA_PATH) -> dict:
    """Run stratified cross-validation tuning, train final artifacts, and save metrics."""
    df = load_clean_dataset(csv_path)
    X_texts = df["model_text"].tolist()
    y_raw = df["label"].tolist()

    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y_raw)
    classes = label_encoder.classes_.tolist()

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    candidate_cs = [1.0, 2.0, 3.5, 5.0, 8.0]

    best_score = (-1.0, float("inf"))
    best_c = 3.5
    best_oof_preds = None
    best_oof_proba = None

    for c_val in candidate_cs:
        oof_proba = np.zeros((len(X_texts), len(classes)), dtype=float)
        for train_idx, val_idx in cv.split(X_texts, y_encoded):
            vec = build_vectorizer()
            X_train = vec.fit_transform([X_texts[i] for i in train_idx])
            X_val = vec.transform([X_texts[i] for i in val_idx])
            clf = LogisticRegression(
                C=c_val,
                max_iter=2000,
                class_weight="balanced",
                random_state=42,
            )
            clf.fit(X_train, y_encoded[train_idx])
            oof_proba[val_idx] = clf.predict_proba(X_val)

        oof_preds = np.argmax(oof_proba, axis=1)
        macro_f1 = float(f1_score(y_encoded, oof_preds, average="macro"))
        loss = float(log_loss(y_encoded, oof_proba))
        score_tuple = (round(macro_f1, 4), -round(loss, 4))
        if score_tuple > (best_score[0], -best_score[1]):
            best_score = (round(macro_f1, 4), round(loss, 4))
            best_c = c_val
            best_oof_preds = oof_preds
            best_oof_proba = oof_proba

    cv_accuracy = float(accuracy_score(y_encoded, best_oof_preds))
    cv_macro_f1 = float(f1_score(y_encoded, best_oof_preds, average="macro"))
    cv_log_loss = float(log_loss(y_encoded, best_oof_proba))
    report = classification_report(
        y_encoded,
        best_oof_preds,
        target_names=classes,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_encoded, best_oof_preds).tolist()

    # Fit final artifacts on the full cleaned dataset
    vectorizer = build_vectorizer()
    X_full = vectorizer.fit_transform(X_texts)
    model = LogisticRegression(
        C=best_c,
        max_iter=2000,
        class_weight="balanced",
        random_state=42,
    )
    model.fit(X_full, y_encoded)

    joblib.dump(model, BASE_DIR / "model.pk1")
    joblib.dump(vectorizer, BASE_DIR / "vectorizer.pk1")
    joblib.dump(label_encoder, BASE_DIR / "label_encoder.pk1")

    class_counts = df["label"].value_counts().to_dict()
    metrics = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_samples": int(len(df)),
        "classes": classes,
        "class_distribution": {k: int(v) for k, v in sorted(class_counts.items())},
        "best_c": best_c,
        "cv_folds": 5,
        "cv_accuracy": round(cv_accuracy, 4),
        "cv_macro_f1": round(cv_macro_f1, 4),
        "cv_log_loss": round(cv_log_loss, 4),
        "per_class_metrics": {
            cls: {
                "precision": round(float(report[cls]["precision"]), 4),
                "recall": round(float(report[cls]["recall"]), 4),
                "f1": round(float(report[cls]["f1-score"]), 4),
                "support": int(report[cls]["support"]),
            }
            for cls in classes
        },
        "confusion_matrix": cm,
        "feature_count": int(X_full.shape[1]),
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    results = train_and_evaluate()
    print(f"Trained on {results['dataset_samples']} unique samples across {len(results['classes'])} classes.")
    print(
        f"5-Fold CV Accuracy: {results['cv_accuracy']:.2%} | "
        f"Macro F1: {results['cv_macro_f1']:.2%} | "
        f"Log Loss: {results['cv_log_loss']:.4f} | Best C={results['best_c']}"
    )
    print("Saved model.pk1, vectorizer.pk1, label_encoder.pk1, and model_metrics.json.")
