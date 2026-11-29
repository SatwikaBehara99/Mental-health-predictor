# 🧠 Mental Health Emotion Detector

An interactive, local-first emotion analysis and self-reflection web application built with **Streamlit** and **scikit-learn**. It classifies written reflections into 7 emotional states (**happy**, **love**, **sad**, **anxious**, **angry**, **depressed**, and **neutral**) with calibrated confidence scores, probability distributions, and transparent feature explanations.

> **Disclaimer:** This is an experimental educational and self-reflection tool—not a medical diagnosis or replacement for professional mental health care.

---

## 🌟 Key Features

- **Improved Hybrid NLP Pipeline (`ml/`)**
  - Text cleaning & normalization (smart quotes, contractions, elongated words).
  - Lightweight typo normalization (`anxius` → `anxious`, `depresed` → `depressed`).
  - Clause-bounded negation tagging (`not happy` → `not_happy`).
  - Hybrid TF-IDF (`word` 1–2 grams + `char_wb` 3–5 grams) with balanced Logistic Regression.
  - Out-of-vocabulary (OOV) & ambiguity guardrails so gibberish or unrelated text is flagged as *Insufficient Signal* instead of producing misleading confidence scores.
  - Word-level feature attribution explaining *why* an emotion was predicted.
- **Modern Multi-Page UI (`ui/`, `app.py`)**
  - **Home**: Hero overview, how-it-works summary, and 7 emotion category cards.
  - **Emotion Analyzer**: Text input with validation, sample prompts, reliability badges, probability distribution bars, and signal explanations.
  - **History & Insights**: Persistent local JSON history (`data/history.json`), keyword search, emotion filters, Altair distribution chart, CSV export, and safe clear/delete controls.
  - **About & Ethics**: Architecture, live cross-validation metrics (`model_metrics.json`), known limitations, and crisis/medical disclaimer.

---

## 🗂️ Project Structure

```text
Mental-health-predictor/
├── app.py                     # Multi-page Streamlit application
├── train_model.py             # Stratified CV training & evaluation script
├── mental-health.csv          # Cleaned & expanded 7-class dataset
├── model.pk1                  # Trained LogisticRegression model
├── vectorizer.pk1             # Hybrid FeatureUnion TF-IDF vectorizer
├── label_encoder.pk1          # LabelEncoder for emotion classes
├── model_metrics.json         # Stratified 5-fold CV evaluation metrics
├── requirements.txt
├── ml/
│   ├── preprocess.py          # Cleaning, typo normalization, negation tagging
│   └── predictor.py           # Inference, calibration, OOV guardrails, explainability
├── services/
│   └── history_store.py       # Local JSON persistence, search/filter, CSV export
├── ui/
│   ├── styles.py              # Design system CSS tokens & responsive styles
│   └── components.py          # Reusable UI cards & probability bars
└── tests/
    ├── test_ml_pipeline.py    # ML & persistence unit tests
    └── test_ui_app.py         # Streamlit AppTest UI flow tests
```

---

## 🚀 Run Locally

1. Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. *(Optional)* Retrain and evaluate the model:
   ```bash
   .\.venv\Scripts\python.exe train_model.py
   ```
3. Launch the Streamlit application:
   ```bash
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
4. Run unit tests:
   ```bash
   .\.venv\Scripts\python.exe -m pytest tests/test_ml_pipeline.py -v
   ```

---

## 📜 License
MIT License. Use responsibly and ethically.
