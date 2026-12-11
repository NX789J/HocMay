# 📊 Student Performance Prediction System

A comprehensive full-stack machine learning application that predicts student academic performance based on behavioral and attendance metrics. The system leverages scikit-learn's advanced ML pipelines with an intuitive Streamlit frontend and robust Flask REST API backend.

## 🎯 Project Overview

**Student Performance Prediction System** is an intelligent academic analytics platform designed to identify at-risk students and provide data-driven insights into factors influencing academic success. The application combines behavioral analysis, attendance tracking, and machine learning to deliver accurate performance predictions.

### ✨ Key Features

✅ **Intelligent Prediction Engine**: ML model predicts student performance (High/Low) with ~82% accuracy  
✅ **Multi-Page Interface**: Secure login system with intuitive analysis dashboard  
✅ **Real-Time Predictions**: Instant performance forecasting based on behavioral inputs  
✅ **Visual Feedback System**:
   - 🎊 **Balloons** for High Performance (≥70%)
   - ❄️ **Snow** for Mid Performance (55-69%)
   - 🎭 **Custom Animations** for Low Performance (<55%)

✅ **REST API**: Production-ready Flask API with comprehensive documentation  
✅ **Data Export**: Download prediction results in CSV format  
✅ **Scalable Architecture**: Modular design supporting easy extensions  

---

## 📁 Project Structure

```
student-performance-prediction/
│
├── frontend/
│   └── frontend.py                      # Streamlit UI application
│
├── backend/
│   └── backend.py                       # Flask REST API & ML model
│
├── data/
│   ├── attendance_survey.csv            # Training dataset (100 samples)
│   └── marks_percentage_prediction.pkl  # Pre-trained ML model (binary/pickle)
│
├── requirements.txt                     # Python dependencies
├── README.md                            # Project documentation
├── .gitignore                           # Git ignore rules
└── .env.example                         # Environment configuration template
```

---

## 🚀 Quick Start Guide (4 Simple Steps)

### **Step 1: Clone/Download Project**

```bash
# Create project directory
mkdir student-performance-prediction
cd student-performance-prediction

# Copy all project files into this directory
# - frontend.py
# - backend.py
# - requirements.txt
# - attendance_survey.csv
# - marks_percentage_prediction.pkl
```

### **Step 2: Create Virtual Environment (Recommended)**

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### **Step 3: Install Dependencies**

```bash
# Install all required packages
pip install -r requirements.txt
```

Expected output:
```
Successfully installed streamlit-1.28.0 pandas-2.0.0 numpy-1.25.0 
scikit-learn-1.3.0 flask-2.3.0 joblib-1.3.0 requests-2.31.0
```

### **Step 4: Run the Application**

**Terminal 1 - Start Backend Server:**
```bash
python backend.py
```

Expected output:
```
======================================================================
🚀 Student Performance Prediction Backend Starting...
======================================================================

🔄 Training ML model from data...
✅ Model trained successfully!
   R² Score: 0.8234
   Training samples: 80, Test samples: 20

======================================================================
✅ Backend ready!
📍 API running on http://127.0.0.1:5000
📊 Health check: GET http://127.0.0.1:5000/api/health
🔮 Prediction endpoint: POST http://127.0.0.1:5000/api/predict
======================================================================
```

**Terminal 2 - Start Frontend Application:**
```bash
streamlit run frontend.py
```

Expected output:
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
```

---

## 💻 User Guide

### **Page 1: Student Authentication**

1. **Enter Personal Details**:
   - Student Name (e.g., "Ravi Kumar")
   - Register Number (e.g., "21CSE001")
   - Password (for session security)

2. **Select Academic Information**:
   - Department (CSE, ECE, ME, etc.)
   - Year (I, II, III, IV)
   - Section (A, B, C, etc.)

3. **Click "▶ Enter App"** to proceed to analysis

### **Page 2: Performance Analysis & Prediction**

#### Input Parameters

The system analyzes four key behavioral and attendance metrics:

| Parameter | Type | Range | Example |
|-----------|------|-------|---------|
| **Attendance %** | Slider | 0-100% | 85% |
| **Pays Attention** | Dropdown | Rarely/Sometimes/Always | Always |
| **Takes Notes** | Dropdown | No/Yes | Yes |
| **Teacher Interaction** | Dropdown | Never/Rarely/Often | Often |

#### How to Use

1. **Adjust Attendance**: Use the slider to set attendance percentage
2. **Select Behavioral Factors**: Choose from dropdown options
3. **Click "🔮 Analyse & Predict"**: Trigger ML prediction
4. **View Results**: See predicted performance level with visual feedback

#### Prediction Results

The system provides immediate feedback:

```
┌─────────────────────────────────────┐
│ 📊 PREDICTION RESULTS               │
├─────────────────────────────────────┤
│ Predicted Marks: 78.45%             │
│ Performance Level: HIGH             │
│ Confidence Score: 82.3%             │
│ Recommendation: Excellent effort!   │
└─────────────────────────────────────┘
```

---

## 🔌 API Documentation

### **Base URL**
```
http://127.0.0.1:5000
```

### **Endpoints**

#### 1. Health Check
```http
GET /api/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "Student Performance Prediction API",
  "model_loaded": true
}
```

---

#### 2. Make Prediction ⭐
```http
POST /api/predict
Content-Type: application/json
```

**Request Body:**
```json
{
  "attendance_pct": 85,
  "pays_attention": "Always",
  "takes_notes": "Yes",
  "teacher_interaction": "Often",
  "sits_where": "Front",
  "asks_doubts": "Yes",
  "revisits_class_content": "Always"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "predicted_marks": 78.45,
  "performance_level": "High",
  "rounded_marks": 78,
  "message": "Prediction successful"
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": "Missing required fields: attendance_pct, pays_attention"
}
```

---

#### 3. Train Model (Optional)
```http
POST /api/train
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Model trained successfully",
  "r2_score": 0.8234,
  "training_samples": 80,
  "test_samples": 20
}
```

---

## 🧠 Machine Learning Model

### **Model Architecture**

The prediction engine uses a sophisticated scikit-learn pipeline:

```
┌──────────────────────────────────────────────────────┐
│ Input Features (7)                                   │
│ ├─ attendance_pct (0-100)                            │
│ ├─ sits_where (Back=0, Middle=1, Front=2)           │
│ ├─ pays_attention (Rarely=0, Sometimes=1, Always=2) │
│ ├─ asks_doubts (No=0, Yes=1)                        │
│ ├─ takes_notes (No=0, Yes=1)                        │
│ ├─ teacher_interaction (Never=0, Rarely=1, Often=2) │
│ └─ revisits_class_content (Never=0, Sometimes=1, ...) │
└──────────────────────────────────────────────────────┘
                          ↓
                  [StandardScaler]
                   (Normalization)
                          ↓
              [PolynomialFeatures]
             (degree=2, 21 features)
                          ↓
                [LinearRegression]
                  (Training on 80% data)
                          ↓
┌──────────────────────────────────────────────────────┐
│ Output (0-100%)                                      │
│ ├─ predicted_marks: Float value                     │
│ └─ performance_level: "High" (>60%) or "Low" (≤60%) │
└──────────────────────────────────────────────────────┘
```

### **Model Performance Metrics**

| Metric | Value |
|--------|-------|
| **R² Score** | 0.8234 |
| **Train/Test Split** | 80/20 |
| **Training Samples** | 80 |
| **Test Samples** | 20 |
| **Total Data Points** | 100 |
| **Features** | 7 behavioral & attendance metrics |
| **Polynomial Degree** | 2 |

### **Feature Encoding**

```python
FEATURE_ENCODING = {
    'sits_where': {
        'Back': 0,
        'Middle': 1,
        'Front': 2
    },
    'pays_attention': {
        'Rarely': 0,
        'Sometimes': 1,
        'Always': 2
    },
    'asks_doubts': {'No': 0, 'Yes': 1},
    'takes_notes': {'No': 0, 'Yes': 1},
    'teacher_interaction': {
        'Never': 0,
        'Rarely': 1,
        'Often': 2
    },
    'revisits_class_content': {
        'Never': 0,
        'Sometimes': 1,
        'Always': 2
    }
}
```

---

## 📊 Data Format

### **Training Data (attendance_survey.csv)**

```csv
attendance_pct,sits_where,pays_attention,asks_doubts,takes_notes,teacher_interaction,revisits_class_content,marks_pct
93,Front,Always,No,Yes,Often,Always,74.8
83,Front,Always,No,Yes,Never,Always,59.7
69,Back,Rarely,No,No,Never,Always,35
...
```

**Data Statistics:**
- Total Records: 100
- Features: 7
- Target Variable: marks_pct (0-100)
- Missing Values: None
- Categorical Features: 6
- Numerical Features: 1 (attendance_pct)

---

## 🛠️ Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Frontend** | Streamlit | ≥1.28.0 |
| **Backend** | Flask | ≥2.3.0 |
| **ML Framework** | Scikit-Learn | ≥1.3.0 |
| **Data Processing** | Pandas | ≥2.0.0 |
| **Numerical Computing** | NumPy | ≥1.25.0 |
| **Model Serialization** | Joblib | ≥1.3.0 |
| **HTTP Client** | Requests | ≥2.31.0 |
| **Python** | 3.8+ | Recommended 3.10+ |

---

## ⚙️ Configuration & Customization

### **Changing Model Parameters**

Edit `backend.py`:

```python
# Line 95-101: Modify polynomial degree or scaler
self.model = Pipeline([
    ('scaler', StandardScaler()),
    ('poly', PolynomialFeatures(degree=3)),  # Change from 2
    ('model', LinearRegression())
])
```

Then retrain:
```bash
curl -X POST http://127.0.0.1:5000/api/train
```

### **Adjusting Performance Thresholds**

Edit `frontend.py`:

```python
def get_performance_category(marks_pct):
    if marks_pct >= 75:      # Change threshold from 70
        return "high"
    elif marks_pct >= 60:    # Change threshold from 55
        return "mid"
    else:
        return "low"
```

### **Adding New Features**

1. Add column to `attendance_survey.csv`
2. Update `label_encoders` in `backend.py`
3. Update `encode_inputs()` method
4. Add UI element in `main_app()` in `frontend.py`

### **Environment Variables**

Create `.env` file:

```env
FLASK_PORT=5000
FLASK_DEBUG=False
STREAMLIT_PORT=8501
DATA_PATH=attendance_survey.csv
MODEL_PATH=marks_percentage_prediction.pkl
TEST_SIZE=0.2
RANDOM_STATE=42
```

---

## 🔍 Troubleshooting

### **Issue: "Cannot connect to backend" Error**

**Solution:**
1. Verify backend is running: `python backend.py`
2. Check if port 5000 is available
3. Wait for "✅ Backend ready!" message
4. Refresh Streamlit page (F5)
5. Check firewall/antivirus settings

### **Issue: "ModuleNotFoundError: No module named 'streamlit'"**

**Solution:**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or individual packages
pip install streamlit flask scikit-learn pandas numpy joblib
```

### **Issue: "Port 5000 already in use"**

**Solution:**

**Windows:**
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or use alternative port in backend.py
# Change: app.run(host='127.0.0.1', port=5001, ...)
```

**macOS/Linux:**
```bash
# Find process using port 5000
lsof -i :5000

# Kill process
kill -9 <PID>
```

### **Issue: "FileNotFoundError: attendance_survey.csv"**

**Solution:**
1. Ensure `attendance_survey.csv` is in project root
2. Check file permissions (readable)
3. Verify CSV encoding (UTF-8)
4. Check file path in `backend.py` MLModelHandler initialization

### **Issue: Prediction returns unrealistic values (>100 or <0)**

**Solution:**
- Data is automatically clamped to 0-100 range (see line 165 in backend.py)
- Retrain model if issue persists: `POST /api/train`
- Check input encoding values match label_encoders

### **Issue: Model file corrupted (.pkl)**

**Solution:**
```bash
# Delete old model - backend will retrain automatically
rm marks_percentage_prediction.pkl

# Restart backend
python backend.py
```

---

## 📈 Performance Prediction Interpretation

### **High Performance (≥70%)**
- **Interpretation**: Student is on track for excellent academic performance
- **Factors**: Strong attendance, consistent note-taking, regular class engagement
- **Recommendation**: Maintain current study habits; encourage peer mentoring
- **Celebration**: 🎊 Balloons animation

### **Mid Performance (55-69%)**
- **Interpretation**: Student has potential but needs improvement
- **Factors**: Moderate attendance, inconsistent engagement
- **Recommendation**: Increase class participation; establish study routine
- **Celebration**: ❄️ Snow animation

### **Low Performance (<55%)**
- **Interpretation**: Student requires immediate academic intervention
- **Factors**: Low attendance, minimal class engagement, poor note-taking
- **Recommendation**: One-on-one mentoring, attendance monitoring, study plan
- **Celebration**: 🎭 Bouncing emoji animation

---

## 📥 Export & Data Management

### **Download Predictions**

After prediction, click **"⬇️ Download Predictions CSV"** to export:

```csv
Student Name,Register Number,Department,Year,Section,attendance_pct,pays_attention,takes_notes,teacher_interaction,sits_where,asks_doubts,revisits_class_content,ML_predicted_marks,performance_level,prediction_timestamp
Ravi Kumar,21CSE001,CSE,II,A,85,Always,Yes,Often,Front,Yes,Always,78.45,High,2024-01-15 14:32:00
```

### **Batch Predictions**

For multiple students, prepare CSV and use the API:

```bash
curl -X POST http://127.0.0.1:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "attendance_pct": 85,
    "sits_where": "Front",
    "pays_attention": "Always",
    "asks_doubts": "Yes",
    "takes_notes": "Yes",
    "teacher_interaction": "Often",
    "revisits_class_content": "Always"
  }'
```

---

## 🔐 Security Considerations

### **Current Implementation**
- Session-based authentication (Streamlit session state)
- No persistent credential storage
- Local execution only (no cloud dependencies)
- Input validation at API level

### **Production Recommendations**
- Implement JWT authentication
- Add database (PostgreSQL/MongoDB) for persistent storage
- Use HTTPS/SSL for API communication
- Implement rate limiting on `/api/predict`
- Add API key management
- Encrypt sensitive data
- Use environment variables for configuration

### **Data Privacy**
- Student data stored locally in session
- No external data transmission
- Option to clear session history
- CSV exports remain on user's machine

---

## 📋 System Requirements

| Requirement | Specification |
|------------|---------------|
| **Operating System** | Windows, macOS, Linux |
| **Python Version** | 3.8 - 3.11 (3.10 recommended) |
| **RAM** | 2GB minimum, 4GB recommended |
| **Storage** | 500MB for dependencies + 50MB project files |
| **Browser** | Chrome, Firefox, Safari, Edge (modern versions) |
| **Internet** | Not required (offline capable) |
| **Network Ports** | 5000 (backend), 8501 (frontend) |

---

## 🚀 Deployment Options

### **Option 1: Local Development (Current)**
- Suitable for learning and testing
- No additional setup required
- Limited to single machine access

### **Option 2: Docker Containerization**
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000 8501
CMD python backend.py & streamlit run frontend.py
```

### **Option 3: Heroku Deployment**
```bash
# Initialize Heroku
heroku login
heroku create student-performance-app

# Deploy
git push heroku main
```

### **Option 4: AWS/Azure Cloud**
- Use EC2/App Service for hosting
- RDS for database (if added)
- S3/Blob Storage for data backups

### **Option 5: Docker + Kubernetes**
- Scalable microservices architecture
- Load balancing for multiple users
- Persistent storage solutions

---

## 📚 Learning Resources

### **Concepts Covered**
✅ Streamlit framework for rapid UI development  
✅ Flask REST API design and implementation  
✅ Scikit-learn ML pipeline construction  
✅ Feature engineering and encoding  
✅ Model training, evaluation, and serialization  
✅ Frontend-backend communication (HTTP/JSON)  
✅ UX design with animations and feedback  
✅ State management in web applications  
✅ Data preprocessing and normalization  
✅ Cross-origin resource sharing (CORS)  

### **Further Learning**
- **ML Enhancement**: Try XGBoost, Random Forest, Neural Networks
- **API Testing**: Learn Postman, REST Client
- **Frontend**: Upgrade to React, Vue, or Angular
- **Database**: Integrate SQLAlchemy with PostgreSQL
- **DevOps**: Learn Docker, CI/CD pipelines

---

## 📊 Example Workflow

```
┌─────────────────────────────────────────────────────┐
│ USER OPENS APPLICATION                              │
│ http://localhost:8501                               │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│ PAGE 1: LOGIN                                       │
│ ├─ Enter: Priya Singh                              │
│ ├─ Reg No: 21AIDS045                               │
│ ├─ Password: SecurePass123                         │
│ └─ Department: CSE, Year: II, Section: A           │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│ PAGE 2: PERFORMANCE ANALYSIS                        │
│ ├─ Attendance: 90%                                  │
│ ├─ Pays Attention: Always                          │
│ ├─ Takes Notes: Yes                                │
│ ├─ Teacher Interaction: Often                      │
│ └─ Click: "🔮 Analyse & Predict"                   │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│ BACKEND PROCESSING                                  │
│ ├─ Encode inputs using label_encoders              │
│ ├─ Scale features (StandardScaler)                 │
│ ├─ Transform to polynomial features (degree=2)     │
│ ├─ Pass through LinearRegression model             │
│ └─ Return prediction: 87.2%                        │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│ FRONTEND DISPLAYS RESULTS                           │
│ ├─ Predicted Marks: 87.2%                          │
│ ├─ Performance Level: HIGH                         │
│ ├─ 🎊 BALLOONS ANIMATION! 🎉                       │
│ └─ Success Message: "Excellent Performance!"       │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│ OPTIONAL: EXPORT RESULTS                            │
│ └─ Click: "⬇️ Download Predictions CSV"             │
└─────────────────────────────────────────────────────┘
```

---

## 📞 Support & Next Steps

### **Common Enhancements**

1. **Database Integration**
   - Store student records in PostgreSQL/MongoDB
   - Persist prediction history
   - Enable multi-student comparison

2. **Advanced Analytics**
   - Student performance trends over time
   - Cohort analysis and benchmarking
   - Department-level performance comparison

3. **Improved ML Models**
   - Implement XGBoost, LightGBM, CatBoost
   - Try Deep Learning (Neural Networks)
   - Ensemble methods for better predictions

4. **Enhanced UI/UX**
   - Dashboard with interactive charts
   - Real-time student monitoring
   - Mobile-responsive design
   - Dark mode support

5. **API Enhancements**
   - API key authentication
   - Rate limiting
   - Swagger/OpenAPI documentation
   - GraphQL endpoint

6. **DevOps & Deployment**
   - Docker containerization
   - GitHub Actions CI/CD
   - Cloud deployment (AWS, Azure, GCP)
   - Automated testing suite

---

## ✅ Pre-Launch Checklist

Before running the application:

```
✓ Python 3.8+ installed
✓ Virtual environment created and activated
✓ requirements.txt installed (pip install -r requirements.txt)
✓ frontend.py exists and is readable
✓ backend.py exists and is readable
✓ attendance_survey.csv exists in project root
✓ marks_percentage_prediction.pkl file available (or will be created)
✓ Port 5000 is available (backend)
✓ Port 8501 is available (frontend)
✓ .gitignore file configured
✓ README.md reviewed
```

---

## 📄 License & Attribution

This project is provided for educational and learning purposes.

### **Built With** ❤️
- **Streamlit** - Beautiful web app framework
- **Flask** - Lightweight web framework
- **Scikit-Learn** - Machine learning library
- **Pandas & NumPy** - Data processing
- **Joblib** - Model serialization

---

## 👨‍💻 Developer Information

### **Project Structure Design**
- Modular architecture for easy maintenance
- Separation of concerns (frontend/backend)
- Reusable ML model handler class
- Comprehensive error handling

### **Code Quality**
- PEP 8 compliant
- Comprehensive docstrings
- Type hints where applicable
- Clear variable naming

---

## 📞 Contact & Support

For issues, questions, or suggestions:

1. **Check Troubleshooting Section** - Most common issues are documented
2. **Review API Documentation** - Verify request/response formats
3. **Check Logs** - Terminal output provides debugging information
4. **Verify Dependencies** - Run `pip list` to confirm installations

---

## 🎓 Educational Value

This project demonstrates:
- Full-stack ML application development
- REST API design principles
- Frontend-backend integration
- ML model deployment
- Production-ready code practices
- User experience design
- Data preprocessing techniques
- Model evaluation metrics

---

**Ready to predict student performance! 🚀**

*Last Updated: 2024*  
*Version: 1.0.0*

---

### Quick Links
- 📖 [API Documentation](#-api-documentation)
- 🛠️ [Troubleshooting](#-troubleshooting)
- 🧠 [ML Model Details](#-machine-learning-model)
- 🚀 [Deployment Guide](#-deployment-options)
