# AI-Driven Smart Hospital Management System

A comprehensive, role-based hospital management web application designed for small and medium hospitals in India, featuring AI-powered appointment load prediction.

## Features

### 🔐 Authentication & Authorization
- User registration and login
- Role-based access control (Admin, Doctor, Patient)
- Secure password hashing using bcrypt
- Session-based authentication

### 👨‍💼 Admin Module
- Add, update, and delete doctors
- View all patients and appointments
- Dashboard with summary statistics
- **AI-powered appointment load prediction** for operational planning

### 👨‍⚕️ Doctor Module
- View assigned appointments
- View patient details
- Update appointment status (pending/completed/cancelled)
- **AI insights** for appointment load prediction

### 👤 Patient Module
- Register and manage profile
- Book appointments with conflict prevention
- View appointment history
- View profile details

### 🤖 AI Feature: Appointment Load Prediction
- Machine learning model using Random Forest Classifier
- Predicts appointment load (low/medium/high) based on:
  - Date (day of week, month, day)
  - Department
  - Doctor (optional)
- Model training script included
- API endpoint for predictions
- **Important**: This AI feature assists in operational planning only. It does NOT provide medical diagnosis or treatment recommendations.

## Tech Stack

- **Backend**: Python 3.8+, Flask (REST API)
- **Database**: PostgreSQL
- **Frontend**: HTML, CSS, JavaScript, Bootstrap 5
- **AI/ML**: Python, pandas, scikit-learn, joblib
- **Authentication**: Session-based (Flask sessions)

## Project Structure

```
.
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration settings
│   ├── models.py              # Database models
│   ├── routes/                # Route blueprints
│   │   ├── auth_routes.py
│   │   ├── admin_routes.py
│   │   ├── doctor_routes.py
│   │   ├── patient_routes.py
│   │   └── ai_routes.py
│   └── services/              # Business logic
│       ├── auth_service.py
│       ├── admin_service.py
│       ├── doctor_service.py
│       ├── patient_service.py
│       └── ai_service.py
├── templates/                 # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── auth/
│   ├── admin/
│   ├── doctor/
│   ├── patient/
│   └── errors/
├── database/
│   └── schema.sql            # Database schema
├── ai_models/                # AI model storage (created at runtime)
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)

### Step 1: Clone/Download the Project
```bash
cd "AI-Driven Smart Hospital Management System"
```

### Step 2: Create Virtual Environment (Recommended)
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Setup PostgreSQL Database

1. Create a PostgreSQL database:
```sql
CREATE DATABASE hospital_db;
```

2. Update database connection in `backend/config.py`:
```python
SQLALCHEMY_DATABASE_URI = 'postgresql://username:password@localhost:5432/hospital_db'
```

3. Run the schema (optional - tables are created automatically):
```bash
psql -U postgres -d hospital_db -f database/schema.sql
```

### Step 5: Configure Environment Variables (Optional)

Create a `.env` file in the project root:
```
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://username:password@localhost:5432/hospital_db
FLASK_DEBUG=True
```

### Step 6: Run the Application

```bash
cd backend
python app.py
```

The application will be available at `http://localhost:5000`

## Default Credentials

**Admin Account:**
- Email: `admin@hospital.com`
- Password: `admin123`

**Note**: Change the default admin password in production!

## Training the AI Model

The AI model is automatically trained when first used. To manually train or retrain:

1. **Via API** (Admin only):
```bash
curl -X POST http://localhost:5000/ai/train
```

2. **Via Python Script**:
```python
from backend.services.ai_service import AIService

success, message, accuracy = AIService.train_model()
print(f"Training: {message}, Accuracy: {accuracy}")
```

## API Endpoints

### Authentication
- `GET/POST /register` - User registration
- `GET/POST /login` - User login
- `GET/POST /logout` - User logout

### Admin
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/doctors` - List all doctors
- `GET/POST /admin/doctors/add` - Add doctor
- `GET/POST /admin/doctors/<id>/update` - Update doctor
- `POST /admin/doctors/<id>/delete` - Delete doctor
- `GET /admin/patients` - List all patients
- `GET /admin/appointments` - List all appointments

### Doctor
- `GET /doctor/dashboard` - Doctor dashboard
- `GET /doctor/appointments` - View appointments
- `POST /doctor/appointments/<id>/update-status` - Update appointment status
- `GET /doctor/patients/<id>` - View patient details

### Patient
- `GET /patient/dashboard` - Patient dashboard
- `GET /patient/appointments` - View appointments
- `GET/POST /patient/appointments/book` - Book appointment
- `GET /patient/profile` - View profile

### AI
- `GET/POST /ai/predict` - Predict appointment load (Admin/Doctor only)
- `POST /ai/train` - Train model (Admin only)
- `POST /ai/update-history` - Update appointment history (Admin only)

## NDHM Compliance

This system is designed with awareness of the **National Digital Health Mission (NDHM)** guidelines for data privacy and security in Indian healthcare systems:

- Role-based data access control
- Secure password hashing
- Session-based authentication
- Data privacy considerations
- AI limitations clearly stated

**Important**: This is a demo system. For production use, ensure:
- Proper encryption of sensitive data
- HIPAA/NDHM compliance audits
- Regular security updates
- Data backup and recovery procedures
- Access logging and monitoring

## AI Feature Disclaimer

**The AI appointment load prediction feature:**
- ✅ Assists in operational planning and resource allocation
- ✅ Helps optimize appointment scheduling
- ✅ Provides insights for hospital management

**The AI feature does NOT:**
- ❌ Provide medical diagnosis
- ❌ Recommend treatments
- ❌ Replace medical professionals
- ❌ Make clinical decisions

## Development Notes

### Database Models
- `User`: Base user authentication
- `Doctor`: Doctor profiles (extends User)
- `Patient`: Patient profiles (extends User)
- `Appointment`: Appointment bookings
- `AppointmentHistory`: Historical data for AI training

### Key Features
- Modular Flask structure with blueprints
- Service layer for business logic
- SQLAlchemy ORM for database operations
- Bootstrap 5 for responsive UI
- Error handling and validation

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check database credentials in `config.py`
- Ensure database exists

### Import Errors
- Make sure you're in the correct directory
- Verify virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### AI Model Not Found
- The model is created automatically on first prediction
- Manually train using `/ai/train` endpoint
- Check `ai_models/` directory exists and is writable

## Future Enhancements (Not in Current Scope)

- Email notifications
- SMS reminders
- Payment integration
- Medical records management
- Prescription management
- Lab reports integration

## License

This project is for educational and demonstration purposes.

## Support

For issues or questions, please refer to the code comments or documentation.

---

**Built with ❤️ by Swayam Barik, Suditi Jena, Supriya Priyadarsani Pradhan & Sriya Priyadarshani for Indian Healthcare System**
