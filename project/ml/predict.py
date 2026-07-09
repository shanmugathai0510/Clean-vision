"""
Prediction module for CleanVision
Loads the trained model and makes predictions
"""
import os
import numpy as np
import tensorflow as tf
from model.preprocess import preprocess_image, preprocess_image_from_bytes

# Model path
MODEL_PATH = 'model/model.h5'

def load_model():
    """Load the trained model"""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model not found at {MODEL_PATH}. Please train the model first using ml/train.py"
        )
    
    model = tf.keras.models.load_model(MODEL_PATH)
    return model

def predict_image(image_path: str = None, image_bytes=None) -> dict:
    """
    Predict if an image shows a clean or unclean area
    
    Args:
        image_path: Path to image file (optional)
        image_bytes: Image file bytes (optional)
        
    Returns:
        Dictionary with prediction results:
        {
            'status': 'clean' or 'unclean',
            'confidence': float (0-1),
            'clean_probability': float,
            'unclean_probability': float
        }
    """
    # Load model
    model = load_model()
    
    # Preprocess image
    if image_path:
        img_array = preprocess_image(image_path)
    elif image_bytes:
        img_array = preprocess_image_from_bytes(image_bytes)
    else:
        raise ValueError("Either image_path or image_bytes must be provided")
    
    # Make prediction
    predictions = model.predict(img_array, verbose=0)
    
    # Get probabilities
    # Assuming binary classification: [clean_prob, unclean_prob]
    # Or single output: [unclean_prob] where clean_prob = 1 - unclean_prob
    if predictions.shape[1] == 2:
        clean_prob = float(predictions[0][0])
        unclean_prob = float(predictions[0][1])
    else:
        # Single output (sigmoid)
        unclean_prob = float(predictions[0][0])
        clean_prob = 1.0 - unclean_prob
    
    # Determine status
    status = 'unclean' if unclean_prob > 0.5 else 'clean'
    confidence = max(clean_prob, unclean_prob)
    
    return {
        'status': status,
        'confidence': confidence,
        'clean_probability': clean_prob,
        'unclean_probability': unclean_prob
    }
