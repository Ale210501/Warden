import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score # <-- MODIFICATO: Import per CV
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import warnings

warnings.filterwarnings('ignore')

# --- Caricamento dataset ---
print("Caricamento dataset...")
# Assicurati che il path sia corretto per il tuo ambiente Kaggle
df = pd.read_csv('C:/Users/narci/Documents/Magistrale/Cyber Security Capstone Project/Progetto/Dataset/dataset_balanced.csv')
print(f"Dataset caricato: {df.shape[0]} righe, {df.shape[1]} colonne")

df = df.fillna(0)

columns_to_drop = ['ts', 'uid', 'id.orig_h', 'id.resp_h', 'source_file', 'tunnel_parents']
columns_to_drop = [col for col in columns_to_drop if col in df.columns]

X = df.drop(columns_to_drop + ['label', 'detailed_label'], axis=1, errors='ignore')
y = df['label']

# --- Encoding ---
label_encoders = {}
categorical_columns = X.select_dtypes(include=['object']).columns
for col in categorical_columns:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col].astype(str))
    label_encoders[col] = le

le_target = LabelEncoder()
y_encoded = le_target.fit_transform(y)

# --- Split ---
# Manteniamo lo split per avere un test set finale completamente vergine dopo la Cross Validation
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

# ==============================================================================
# --- INIZIO BLOCCO MODIFICATO: K-FOLD CV CON PARAMETRI FISSI ---
# ==============================================================================

print("\n" + "="*50)
print("CONFIGURAZIONE MODELLO E K-FOLD CROSS VALIDATION")
print("="*50)

# 1. Definizione dei parametri presi dall'immagine
best_params = {
    'bootstrap': False,
    'max_depth': None,
    'min_samples_leaf': 1,
    'min_samples_split': 2,
    'n_estimators': 157,
    'n_jobs': -1,        # Utilizza tutti i core della CPU
    'random_state': 42   # Per riproducibilità
}

print(f"Parametri impostati manualmente: {best_params}")

# 2. Istanza del modello
rf_model = RandomForestClassifier(**best_params)

# 3. Configurazione della K-Fold (Stratified è meglio per classificazione)
k_folds = 5
skf = StratifiedKFold(n_splits=k_folds, shuffle=True, random_state=42)

print(f"\nAvvio della Cross-Validation a {k_folds} fold sul training set...")

# 4. Esecuzione della Cross Validation
cv_scores = cross_val_score(rf_model, X_train, y_train, cv=skf, scoring='accuracy')

print(f"\nRisultati Cross-Validation (Accuracy per ogni fold):")
print(cv_scores)
print(f"\nAccuracy Media CV: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

# ==============================================================================
# --- FINE BLOCCO MODIFICATO ---
# ==============================================================================


# --- Addestramento modello finale ---
print("\nAddestramento modello finale sull'intero Training Set...")
# Addestriamo il modello su tutti i dati di training (dopo aver verificato la bontà con la CV)
rf_model.fit(X_train, y_train)

# --- Valutazione ---
print("\nValutazione sul Test Set (dati mai visti)...")
y_pred = rf_model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Accuracy finale sul test set: {accuracy:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=le_target.classes_, digits=4))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# --- Importanza feature ---
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)

print("\nTop 10 Feature più importanti:")
print(feature_importance.head(10))

# --- Salvataggio ---
print("\nSalvataggio del modello e degli encoder...")
joblib.dump(rf_model, 'random_forest_best_model.pkl')
joblib.dump(le_target, 'label_encoder.pkl')
joblib.dump(label_encoders, 'feature_encoders.pkl')
joblib.dump(X.columns.tolist(), 'feature_names.pkl')

print("\nFile salvati:")
print("- random_forest_best_model.pkl (modello finale)")
print("- label_encoder.pkl (encoder per le etichette)")
print("- feature_encoders.pkl (encoder per le feature)")
print("- feature_names.pkl (nomi delle feature)")