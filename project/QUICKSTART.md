# 🚀 Quick Start Guide - CleanVision

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set Up Dataset Structure

```bash
python setup_dataset.py
```

This creates the folder structure. Then add your images:
- `dataset/train/clean/` - Clean area images
- `dataset/train/unclean/` - Unclean area images
- `dataset/validation/clean/` - Validation clean images
- `dataset/validation/unclean/` - Validation unclean images

## Step 3: Train the Model

```bash
python ml/train.py
```

Wait for training to complete (10-30 minutes depending on dataset size).

## Step 4: Run the Application

```bash
python app.py
```

## Step 5: Access the Application

Open your browser and go to: `http://127.0.0.1:5000`

## 🎯 Quick Test (Without Training)

If you want to test the application structure without training first:

1. Create a dummy model file (the app will show an error, but you can test the UI)
2. Or use a pre-trained model if available

**Note**: The `/api/predict` endpoint requires a trained model to work.

## 📝 Default Configuration

- **Port**: 5000
- **Host**: 0.0.0.0 (accessible from network)
- **Database**: SQLite (auto-created)
- **Upload Limit**: 16MB per image

## 🔧 Troubleshooting

### "Model not found" error
- Train the model first: `python ml/train.py`

### Database errors
- Delete `database/cleanvision.db` and restart the app

### Port already in use
- Change port in `app.py`: `app.run(port=5001)`

---

**Happy coding! 🎉**
