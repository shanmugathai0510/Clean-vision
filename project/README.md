# 🧹 CleanVision - AI-Powered Detection of Unclean Areas from Images

CleanVision is a Flask-based web application that uses deep learning (CNN) to detect clean and unclean areas from uploaded images. The system includes a reward points system to incentivize users to contribute by uploading images.

## ✨ Features

- **AI-Powered Detection**: Uses MobileNetV2 transfer learning to classify images as clean or unclean
- **Reward System**: Earn points for contributions (10 points for unclean, 2 points for clean)
- **User Profiles**: Track your total points, contributions, and submission history
- **Leaderboard**: See top contributors ranked by points
- **Modern UI**: Beautiful, responsive web interface
- **Database Integration**: SQLite database for users and reports

## 📁 Project Structure

```
cleanvision/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── static/
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   └── js/
│       ├── main.js       # Main page JavaScript
│       ├── leaderboard.js # Leaderboard JavaScript
│       └── rewards.js    # Rewards page JavaScript
├── templates/
│   ├── index.html        # Main upload page
│   ├── leaderboard.html  # Leaderboard page
│   └── rewards.html      # Rewards/profile page
├── database/
│   ├── db.py            # Database operations
│   └── cleanvision.db   # SQLite database (created automatically)
├── model/
│   ├── model.h5         # Trained CNN model (generated after training)
│   ├── preprocess.py    # Image preprocessing utilities
│   └── training_history.png # Training graphs (generated after training)
├── ml/
│   ├── train.py         # Model training script
│   └── predict.py       # Prediction module
├── uploads/             # Directory for uploaded images
└── dataset/             # Training dataset (you need to create this)
    ├── train/
    │   ├── clean/
    │   └── unclean/
    └── validation/
        ├── clean/
        └── unclean/
```

## 🚀 Installation & Setup

### 1. Clone or Download the Project

```bash
cd cleanvision
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare Dataset

Create the following directory structure and add your training images:

```
dataset/
├── train/
│   ├── clean/        # Put clean area images here
│   └── unclean/      # Put unclean area images here
└── validation/
    ├── clean/        # Put validation clean images here
    └── unclean/      # Put validation unclean images here
```

**Note**: You need at least 50-100 images per class for decent results. More images = better accuracy.

### 5. Train the Model

```bash
python ml/train.py
```

This will:
- Create a CNN model using MobileNetV2 transfer learning
- Train on your dataset
- Save the model to `model/model.h5`
- Generate training history graphs

**Training time**: Depends on dataset size and hardware (typically 10-30 minutes)

### 6. Run the Application

```bash
python app.py
```

The application will:
- Initialize the database automatically
- Start the Flask server
- Be accessible at `http://127.0.0.1:5000`

## 📖 Usage

### Uploading Images

1. Go to the home page
2. Enter your username
3. (Optional) Enter location/GPS coordinates
4. Select an image file
5. Click "Analyze Image"
6. View the prediction result and earned reward points

### Viewing Leaderboard

1. Click "Leaderboard" in the navigation
2. See top contributors ranked by total points

### Viewing Your Profile

1. Click "My Rewards" in the navigation
2. Enter your username
3. Click "Load Profile"
4. View your points, badges, and submission history

## 🎯 Reward System

- **Unclean Detection**: 10 reward points
- **Clean Detection**: 2 reward points

Points are automatically added to your total when you submit an image.

## 🔌 API Endpoints

### POST `/api/predict`
Upload an image and get prediction.

**Form Data:**
- `image`: Image file
- `username`: Username (required)
- `location`: Location/GPS (optional)

**Response:**
```json
{
  "success": true,
  "prediction": {
    "status": "unclean",
    "confidence": 0.95,
    "clean_probability": 0.05,
    "unclean_probability": 0.95
  },
  "metadata": {
    "image_name": "image.jpg",
    "timestamp": "2024-01-01T12:00:00",
    "location": "GPS coordinates",
    "report_id": 1
  },
  "rewards": {
    "points_awarded": 10,
    "total_points": 10,
    "contribution_count": 1
  }
}
```

### GET `/api/leaderboard?limit=10`
Get top users leaderboard.

**Response:**
```json
{
  "success": true,
  "leaderboard": [
    {
      "user_id": 1,
      "username": "user1",
      "total_points": 100,
      "contribution_count": 15,
      "last_active": "2024-01-01T12:00:00"
    }
  ],
  "total_users": 10,
  "total_reports": 50
}
```

### GET `/api/user/<username>`
Get user profile and reports.

**Response:**
```json
{
  "success": true,
  "user": {
    "user_id": 1,
    "username": "user1",
    "total_points": 100,
    "contribution_count": 15,
    "last_active": "2024-01-01T12:00:00"
  },
  "reports": [...]
}
```

### GET `/api/stats`
Get overall statistics.

## 🛠️ Technologies Used

- **Backend**: Flask (Python)
- **Machine Learning**: TensorFlow/Keras, MobileNetV2
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **Image Processing**: Pillow (PIL)

## 📝 Model Details

- **Architecture**: MobileNetV2 (Transfer Learning)
- **Input Size**: 224x224x3 (RGB)
- **Output**: Binary classification (Clean/Unclean)
- **Training**: Data augmentation, early stopping, learning rate reduction

## 🔧 Configuration

You can modify these settings in `ml/train.py`:

- `IMG_SIZE`: Image dimensions (default: 224x224)
- `BATCH_SIZE`: Training batch size (default: 32)
- `EPOCHS`: Number of training epochs (default: 10)
- `LEARNING_RATE`: Learning rate (default: 0.0001)

## 🐛 Troubleshooting

### Model Not Found Error
- Make sure you've trained the model first using `python ml/train.py`
- Check that `model/model.h5` exists

### Database Errors
- The database is created automatically on first run
- If issues occur, delete `database/cleanvision.db` and restart the app

### Training Issues
- Ensure your dataset has images in the correct folders
- Check that images are valid (JPG, PNG, etc.)
- More training data generally improves accuracy

## 📄 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests.

## 📧 Support

For questions or issues, please open an issue on the repository.

---

**Built with ❤️ using Flask and TensorFlow**
