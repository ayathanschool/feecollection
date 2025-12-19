# Fee Collection System - Python Backend

A complete Python rewrite of the Google Apps Script backend using FastAPI and SQLite.

## ✨ Features

- 🚀 **FastAPI** - Modern, fast Python web framework
- 💾 **SQLite** - Simple, file-based database (no server needed)
- 🔐 **Authentication** - User login with role-based permissions
- 💰 **Partial Payments** - Support for partial fee payments
- 📊 **Reports** - Student fee status and payment history
- 🔄 **Migration Tool** - Import data from Google Sheets

## 🎯 Tech Stack

- **Backend**: FastAPI (Python 3.8+)
- **Database**: SQLite (upgradable to PostgreSQL)
- **ORM**: SQLAlchemy
- **API**: RESTful JSON API

## 📦 Installation

### Step 1: Install Python

Make sure you have Python 3.8 or higher installed:
```bash
python --version
```

### Step 2: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Set Up Environment

```bash
# Copy the example environment file
copy .env.example .env

# Edit .env and set your API_KEY
```

### Step 4: Migrate Data (Optional)

If you have existing data in Google Sheets:
```bash
python migrate_from_sheets.py
```

Or create sample data:
```bash
python migrate_from_sheets.py
# Choose 'n' when asked about Google Sheets
```

### Step 5: Run the Server

```bash
python main.py
```

The API will be available at: **http://localhost:8000**

## 🧪 Testing

Test the API:
```bash
# Health check
curl http://localhost:8000/api/ping

# Get students (requires API key)
curl "http://localhost:8000/api/students?key=feemgr-2025"
```

## 📖 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 API Endpoints

### Public Endpoints
- `GET /` - Health check
- `GET /api/ping` - Ping without auth
- `POST /api/login` - User authentication

### Protected Endpoints (require API key)
- `GET /api/students?key={API_KEY}` - Get all students
- `GET /api/feeheads?key={API_KEY}` - Get fee structure
- `GET /api/transactions?key={API_KEY}` - Get all transactions
- `GET /api/users?key={API_KEY}` - Get all users
- `GET /api/studentFeeStatus?admNo={admNo}&key={API_KEY}` - Get student fee status
- `POST /api/addPaymentBatch` - Add payment
- `POST /api/bulkPayment` - Bulk payment processing
- `POST /api/voidReceipt` - Void a receipt
- `POST /api/unvoidReceipt` - Unvoid a receipt

## 🚀 Deployment

### Option 1: Railway (Recommended - Free Tier)

1. Create account at https://railway.app
2. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   ```
3. Deploy:
   ```bash
   railway login
   railway init
   railway up
   ```

### Option 2: Render (Free Tier)

1. Create account at https://render.com
2. Create new Web Service
3. Connect your GitHub repository
4. Set build command: `pip install -r backend/requirements.txt`
5. Set start command: `python backend/main.py`

### Option 3: PythonAnywhere (Free Tier)

1. Create account at https://www.pythonanywhere.com
2. Upload your code
3. Create a web app with manual configuration
4. Set up WSGI file for FastAPI

## 🔒 Security Notes

- Change the default API_KEY in production
- Use environment variables for sensitive data
- Enable HTTPS in production
- Use strong passwords for user accounts
- Consider using JWT tokens instead of API keys

## 📁 Project Structure

```
backend/
├── main.py              # FastAPI application and routes
├── models.py            # SQLAlchemy database models
├── database.py          # Database configuration
├── auth.py              # Authentication helpers
├── migrate_from_sheets.py  # Migration tool
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
└── README.md           # This file
```

## 🆘 Troubleshooting

### Database locked error
- Close other connections to the database
- Ensure only one instance of the app is running

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`

### Port already in use
- Change PORT in .env file
- Or stop the process using port 8000

## 📝 License

MIT License - Free to use and modify
