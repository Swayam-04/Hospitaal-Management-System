# Quick Setup Guide

## Prerequisites
- Python 3.8+
- PostgreSQL 12+
- pip

## Step-by-Step Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup PostgreSQL Database

Create a new database:
```sql
CREATE DATABASE hospital_db;
```

Update `backend/config.py` with your database credentials:
```python
SQLALCHEMY_DATABASE_URI = 'postgresql://username:password@localhost:5432/hospital_db'
```

### 3. Run the Application

```bash
cd backend
python app.py
```

The application will:
- Create all database tables automatically
- Create default admin user (admin@hospital.com / admin123)

### 4. Access the Application

Open your browser and go to: `http://localhost:5000`

### 5. Login as Admin

- Email: `admin@hospital.com`
- Password: `admin123`

**Important**: Change the default admin password after first login!

## Training the AI Model

The AI model will be automatically trained when you first use the prediction feature. To manually train:

1. Login as admin
2. Go to Admin Dashboard
3. Use the AI prediction feature (it will train automatically if no model exists)

Or use the API:
```bash
curl -X POST http://localhost:5000/ai/train
```

## Troubleshooting

### Database Connection Error
- Verify PostgreSQL is running
- Check database credentials in `backend/config.py`
- Ensure the database exists

### Import Errors
- Make sure you're in the `backend` directory when running `python app.py`
- Verify all dependencies are installed: `pip install -r requirements.txt`

### AI Model Not Working
- The model is created automatically on first prediction
- Check that `ai_models/` directory is writable
- Manually train using `/ai/train` endpoint

## Next Steps

1. Add doctors via Admin Dashboard
2. Register patients
3. Book appointments
4. Use AI prediction feature for operational planning
