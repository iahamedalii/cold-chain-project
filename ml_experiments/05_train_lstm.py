import numpy as np
import matplotlib.pyplot as plt
from tensorflow import keras
import os
import sys

# --- CONFIG: change this one line to switch between dummy and real data ---
DATA_PREFIX = "real"   # options: "real" or "dummy"
# ---------------------------------------------------------------------

sys.path.append(os.path.dirname(__file__))
from importlib import import_module
model_def = import_module("04_model_definition")

# --- Step A: Load tensors based on DATA_PREFIX ---
if DATA_PREFIX == "real":
    X_train = np.load("data/processed/real_X_train.npy")
    y_train = np.load("data/processed/real_y_train.npy")
    X_val = np.load("data/processed/real_X_val.npy")
    y_val = np.load("data/processed/real_y_val.npy")
else:
    X_train = np.load("data/processed/X_train.npy")
    y_train = np.load("data/processed/y_train.npy")
    X_val = np.load("data/processed/X_val.npy")
    y_val = np.load("data/processed/y_val.npy")

print(f"Training on '{DATA_PREFIX}' data")
print(f"X_train: {X_train.shape}, X_val: {X_val.shape}")

# --- Step B: Build the model ---
seq_len = X_train.shape[1]
n_features = X_train.shape[2]
model = model_def.build_lstm_model(seq_len, n_features)

# --- Step C: Callbacks ---
os.makedirs("backend/app/ml", exist_ok=True)
os.makedirs("docs", exist_ok=True)

checkpoint_path = f"backend/app/ml/lstm_spoilage_model_{DATA_PREFIX}.keras"

early_stop = keras.callbacks.EarlyStopping(
    monitor="val_loss",
    patience=8,
    restore_best_weights=True
)

checkpoint = keras.callbacks.ModelCheckpoint(
    filepath=checkpoint_path,
    monitor="val_loss",
    save_best_only=True
)

# --- Step D: Train ---
history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=50,
    batch_size=16,
    callbacks=[early_stop, checkpoint],
    verbose=1
)

print(f"\nModel saved to {checkpoint_path}")

# --- Step E: Plot training curves ---
fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].plot(history.history["loss"], label="Train Loss")
axes[0].plot(history.history["val_loss"], label="Val Loss")
axes[0].set_title(f"Loss over Epochs ({DATA_PREFIX} data)")
axes[0].set_xlabel("Epoch")
axes[0].set_ylabel("Binary Crossentropy Loss")
axes[0].legend()

axes[1].plot(history.history["accuracy"], label="Train Accuracy")
axes[1].plot(history.history["val_accuracy"], label="Val Accuracy")
axes[1].set_title(f"Accuracy over Epochs ({DATA_PREFIX} data)")
axes[1].set_xlabel("Epoch")
axes[1].set_ylabel("Accuracy")
axes[1].legend()

plt.tight_layout()
plot_path = f"docs/training_curves_{DATA_PREFIX}.png"
plt.savefig(plot_path)
print(f"Saved training curves to {plot_path}")

# --- Step F: Final metrics summary ---
final_epoch = len(history.history["loss"])
print(f"\nTrained for {final_epoch} epochs (early stopping may have triggered before 50)")
print(f"Final train accuracy: {history.history['accuracy'][-1]:.4f}")
print(f"Final val accuracy:   {history.history['val_accuracy'][-1]:.4f}")
print(f"Final val AUC:        {history.history['val_auc'][-1]:.4f}")