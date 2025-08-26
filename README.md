# 🩺 Thyroid Health Assessment System

A comprehensive Streamlit-based web application for thyroid health assessment, featuring AI-powered health assistance and user management.

## ✨ Features

- **🔐 User Authentication**: Secure login/register system with admin dashboard
- **🏥 Thyroid Assessment**: Comprehensive thyroid function test analysis (T3, T4, TSH)
- **🤖 AI Health Assistant**: Integrated Chatbase chatbot for health queries
- **📊 Patient Management**: Admin-only access to patient history and statistics
- **💡 Smart Recommendations**: Diet and lifestyle advice for different thyroid conditions
- **📱 Responsive UI**: Modern, attractive interface with gradient themes

## 🚀 Live Demo

Access the application at: [Your Streamlit Cloud URL]

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Setup
1. Clone the repository:
```bash
git clone https://github.com/raviraj816/thyroid-anomaly-prediction.git
cd thyroid-anomaly-prediction
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

4. Open your browser and navigate to `http://localhost:8501`

## 📋 Dependencies

- `streamlit` - Web application framework
- `pandas` - Data manipulation and analysis
- `hashlib` - Password hashing
- `datetime` - Date and time handling

## 🔧 Configuration

### Default Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- **Email**: `admin@thyroidhealth.com`

### Environment Variables
- `ADMIN_PASSWORD`: Admin password (default: "admin123")
- `DATA_FILE`: Patient data storage file (default: "patient_data.csv")
- `USERS_FILE`: User data storage file (default: "users.csv")

## 📱 Usage

### For Patients
1. Register a new account or login
2. Navigate to "Patient Assessment"
3. Enter your thyroid test values (T3, T4, TSH)
4. Get instant analysis and recommendations
5. Use the AI Health Assistant for additional questions

### For Administrators
1. Login with admin credentials
2. Access "Patient History" to view all assessments
3. Monitor user registrations in "Admin Dashboard"
4. Download patient data for analysis

## 🏗️ Project Structure

```
thyroid-anomaly-prediction/
├── app.py                 # Main application file
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── .gitignore            # Git ignore file
├── users.csv             # User data storage
└── patient_data.csv      # Patient assessment data
```

## 🔒 Security Features

- Password hashing using SHA-256
- Role-based access control
- Admin-only patient data access
- Secure session management

## 🤖 AI Integration

The application integrates with Chatbase AI chatbot to provide:
- Thyroid health information
- Diet recommendations
- Symptom explanations
- General health guidance

## 📊 Data Storage

- **User Data**: Stored in `users.csv` with encrypted passwords
- **Patient Data**: Stored in `patient_data.csv` with assessment results
- **Session Data**: Managed through Streamlit session state

## 🚀 Deployment

### Streamlit Cloud
1. Push your code to GitHub
2. Connect your repository to [Streamlit Cloud](https://streamlit.io/cloud)
3. Deploy automatically

### Local Deployment
```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍⚕️ Medical Disclaimer

This application is for educational and informational purposes only. It is not intended to replace professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare providers for medical concerns.

## 📞 Support

For support and questions:
- Create an issue in this repository
- Contact: [Your Contact Information]

## 🙏 Acknowledgments

- Streamlit team for the amazing framework
- Chatbase for AI chatbot integration
- Medical professionals for thyroid health insights

---

**Made with ❤️ for better thyroid health awareness**

