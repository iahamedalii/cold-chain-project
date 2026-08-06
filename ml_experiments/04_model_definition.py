import tensorflow as tf
from tensorflow import keras
from keras import layers

def build_lstm_model(seq_len, n_features):
    model = keras.Sequential([
        # Input layer: tells Keras the shape of one sample (60 timesteps, n_features columns)
        layers.Input(shape=(seq_len, n_features)),

        # First LSTM layer: 64 units, returns a sequence (not just final output)
        # because the next layer is also an LSTM and needs a full sequence as input
        layers.LSTM(64, return_sequences=True),
        layers.Dropout(0.3),  # regularization now, MC Dropout uncertainty later (Phase 5)

        # Second LSTM layer: 32 units, returns only the final timestep's output
        # since nothing after this needs a sequence anymore
        layers.LSTM(32, return_sequences=False),
        layers.Dropout(0.3),

        # Output layer: single neuron, sigmoid squashes it to a 0-1 probability
        # this directly matches "spoilage_risk" in your contract
        layers.Dense(1, activation="sigmoid")
    ])

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss="binary_crossentropy",
        metrics=["accuracy", keras.metrics.AUC(name="auc")]
    )
    return model


# Only runs when this file is executed directly (not when imported elsewhere later)
if __name__ == "__main__":
    import numpy as np

    # Load the shapes from Milestone 3's saved tensors, just to build correctly
    X_train = np.load("data/processed/X_train.npy")
    seq_len = X_train.shape[1]
    n_features = X_train.shape[2]

    model = build_lstm_model(seq_len, n_features)
    model.summary()