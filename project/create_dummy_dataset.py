"""
Script to create dummy/sample images for training demonstration
This creates simple colored images to allow training to proceed
For real use, replace these with actual clean/unclean area images
"""
import os
import numpy as np
from PIL import Image

def create_dummy_images():
    """Create dummy training images"""
    # Create directories
    directories = {
        'dataset/train/clean': 20,
        'dataset/train/unclean': 20,
        'dataset/validation/clean': 5,
        'dataset/validation/unclean': 5
    }
    
    print("Creating dummy training images...")
    print("NOTE: These are placeholder images for demonstration.")
    print("For real predictions, replace with actual clean/unclean area photos.\n")
    
    for directory, count in directories.items():
        os.makedirs(directory, exist_ok=True)
        
        for i in range(count):
            # Create a simple colored image
            # Clean images: lighter colors (green/blue tones)
            # Unclean images: darker/muddier colors (brown/gray tones)
            if 'clean' in directory:
                # Clean: bright, clean colors
                img_array = np.random.randint(200, 255, (224, 224, 3), dtype=np.uint8)
                # Add some green/blue tint
                img_array[:, :, 0] = np.clip(img_array[:, :, 0] - 20, 0, 255)  # Less red
                img_array[:, :, 1] = np.clip(img_array[:, :, 1] + 10, 0, 255)   # More green
            else:
                # Unclean: darker, muddier colors
                img_array = np.random.randint(50, 150, (224, 224, 3), dtype=np.uint8)
                # Add brown/gray tint
                img_array[:, :, 0] = np.clip(img_array[:, :, 0] + 30, 0, 255)  # More red
                img_array[:, :, 2] = np.clip(img_array[:, :, 2] - 20, 0, 255)  # Less blue
            
            # Convert to PIL Image and save
            img = Image.fromarray(img_array)
            img_path = os.path.join(directory, f'image_{i+1:03d}.jpg')
            img.save(img_path, 'JPEG')
        
        print(f"[OK] Created {count} images in {directory}/")
    
    print("\n" + "="*60)
    print("Dummy dataset created successfully!")
    print("="*60)
    print("\nYou can now train the model with: python ml/train.py")
    print("\nIMPORTANT: These are placeholder images.")
    print("For real predictions, replace them with actual photos of:")
    print("  - Clean areas (well-maintained spaces, clean surfaces)")
    print("  - Unclean areas (dirty surfaces, litter, stains, etc.)")

if __name__ == '__main__':
    create_dummy_images()
