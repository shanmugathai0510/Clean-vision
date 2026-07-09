"""
Helper script to create dataset directory structure
Run this script to set up the folder structure for your training dataset
"""
import os

def create_dataset_structure():
    """Create the dataset directory structure"""
    directories = [
        'dataset/train/clean',
        'dataset/train/unclean',
        'dataset/validation/clean',
        'dataset/validation/unclean'
    ]
    
    print("Creating dataset directory structure...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"[OK] Created: {directory}/")
    
    print("\n" + "="*50)
    print("Dataset structure created successfully!")
    print("="*50)
    print("\nNext steps:")
    print("1. Add your training images to:")
    print("   - dataset/train/clean/ (clean area images)")
    print("   - dataset/train/unclean/ (unclean area images)")
    print("\n2. Add your validation images to:")
    print("   - dataset/validation/clean/ (clean area images)")
    print("   - dataset/validation/unclean/ (unclean area images)")
    print("\n3. Recommended: At least 50-100 images per class for good results")
    print("\n4. After adding images, train the model with:")
    print("   python ml/train.py")

if __name__ == '__main__':
    create_dataset_structure()
