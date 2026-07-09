"""
Training script for CleanVision CNN model
Uses transfer learning with MobileNetV2
"""
import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

# Configuration
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 10
LEARNING_RATE = 0.0001
DATASET_DIR = 'dataset'
MODEL_DIR = 'model'
MODEL_PATH = os.path.join(MODEL_DIR, 'model.h5')

def create_model():
    """
    Create a CNN model using MobileNetV2 transfer learning
    """
    # Load MobileNetV2 as base model (pre-trained on ImageNet)
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base model layers
    base_model.trainable = False
    
    # Build model
    model = keras.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.2),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.2),
        layers.Dense(2, activation='softmax')  # Binary classification: clean, unclean
    ])
    
    # Compile model
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def train_model():
    """
    Train the model on the dataset
    """
    # Check if dataset exists
    train_dir = os.path.join(DATASET_DIR, 'train')
    if not os.path.exists(train_dir):
        print(f"Error: Dataset directory '{train_dir}' not found!")
        print("Please create the following structure:")
        print("dataset/")
        print("  train/")
        print("    clean/")
        print("    unclean/")
        print("  validation/")
        print("    clean/")
        print("    unclean/")
        return
    
    # Create model directory
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # Data augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        fill_mode='nearest'
    )
    
    # Only rescaling for validation
    val_datagen = ImageDataGenerator(rescale=1./255)
    
    # Create data generators
    train_generator = train_datagen.flow_from_directory(
        os.path.join(train_dir),
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        shuffle=True
    )
    
    val_dir = os.path.join(DATASET_DIR, 'validation')
    if os.path.exists(val_dir):
        val_generator = val_datagen.flow_from_directory(
            val_dir,
            target_size=IMG_SIZE,
            batch_size=BATCH_SIZE,
            class_mode='categorical',
            shuffle=False
        )
    else:
        val_generator = None
        print("Warning: Validation directory not found. Using only training data.")
    
    # Create model
    print("Creating model...")
    model = create_model()
    
    # Print model summary
    model.summary()
    
    # Callbacks
    callbacks = [
        keras.callbacks.ModelCheckpoint(
            MODEL_PATH,
            save_best_only=True,
            monitor='val_accuracy' if val_generator else 'accuracy',
            mode='max'
        ),
        keras.callbacks.EarlyStopping(
            monitor='val_accuracy' if val_generator else 'accuracy',
            patience=5,
            restore_best_weights=True
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss' if val_generator else 'loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7
        )
    ]
    
    # Train model
    print("Starting training...")
    if val_generator:
        history = model.fit(
            train_generator,
            epochs=EPOCHS,
            validation_data=val_generator,
            callbacks=callbacks,
            verbose=1
        )
    else:
        history = model.fit(
            train_generator,
            epochs=EPOCHS,
            callbacks=callbacks,
            verbose=1
        )
    
    # Save final model
    model.save(MODEL_PATH)
    print(f"\nModel saved to {MODEL_PATH}")
    
    # Plot training history
    plot_training_history(history)
    
    print("\nTraining completed!")
    print(f"Final accuracy: {max(history.history['accuracy']):.4f}")
    if val_generator:
        print(f"Final validation accuracy: {max(history.history['val_accuracy']):.4f}")

def plot_training_history(history):
    """
    Plot training accuracy and loss
    """
    os.makedirs('model', exist_ok=True)
    
    # Accuracy plot
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(history.history['accuracy'], label='Training Accuracy')
    if 'val_accuracy' in history.history:
        plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.title('Model Accuracy')
    plt.legend()
    plt.grid(True)
    
    # Loss plot
    plt.subplot(1, 2, 2)
    plt.plot(history.history['loss'], label='Training Loss')
    if 'val_loss' in history.history:
        plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Model Loss')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('model/training_history.png')
    print("Training history plot saved to model/training_history.png")

if __name__ == '__main__':
    print("=" * 50)
    print("CleanVision Model Training")
    print("=" * 50)
    train_model()
