"""
Image preprocessing utilities for CleanVision model
"""
import numpy as np
from PIL import Image
import tensorflow as tf

# Image dimensions expected by the model
IMG_SIZE = (224, 224)

def preprocess_image(image_path: str) -> np.ndarray:
    """
    Preprocess an image for model prediction
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Preprocessed image array ready for model input
    """
    # Load image
    img = Image.open(image_path)
    
    # Convert to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Resize to model input size
    img = img.resize(IMG_SIZE)
    
    # Convert to array and normalize to [0, 1]
    img_array = np.array(img) / 255.0
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array

def preprocess_image_from_bytes(image_bytes) -> np.ndarray:
    """
    Preprocess an image from bytes (e.g., from Flask upload)
    
    Args:
        image_bytes: Image file bytes
        
    Returns:
        Preprocessed image array ready for model input
    """
    # Load image from bytes
    img = Image.open(image_bytes)
    
    # Convert to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Resize to model input size
    img = img.resize(IMG_SIZE)
    
    # Convert to array and normalize to [0, 1]
    img_array = np.array(img) / 255.0
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array
