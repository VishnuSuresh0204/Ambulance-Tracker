# 🚑 Ambulance Tracker System

A premium, modern emergency response management platform designed to bridge the gap between patients, ambulance services, and hospitals. Featuring real-time mission management, glassmorphic UI, and critical patient data reporting.

## ✨ Features

- **User Portal**: Instant ambulance booking, live tracking, and feedback system.
- **Hospital Portal**: Fleet management, emergency request monitoring, and diagnostic report access.
- **Ambulance Portal**: Duty desk management, mission tracking, and real-time patient enrollment.
- **Premium UI**: Modern CSS-based design with glassmorphism, blur effects, and responsive layout.
- **Critical Reporting**: Direct transmission of patient vitals and condition from the field to the ER.

## 🚀 Tech Stack

- **Backend**: Django (Python)
- **Frontend**: Vanilla CSS (Premium Custom Design), HTML5, FontAwesome
- **Database**: SQLite (Development) / PostgreSQL (Production ready)
- **Security**: Django Authentication & Session Management

## 🛠️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/VishnuSuresh0204/Ambulance-Tracker.git
   cd Ambulance-Tracker
   ```

2. **Initialize Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install django
   ```

4. **Run Migrations**:
   ```bash
   python public/manage.py migrate
   ```

5. **Start Server**:
   ```bash
   python public/manage.py runserver
   ```

6. **Access Portals**: 
   - Admin: `http://localhost:8000/admin_home`
   - User: `http://localhost:8000/user_home`
   - Hospital: `http://localhost:8000/hospital_home`
   - Ambulance: `http://localhost:8000/ambulance_home`

## 🎨 Design Philosophy

The project utilizes a **Cyber Obsidian** aesthetic characterized by:
- Deep charcoal backgrounds (`#2b2d42`)
- Vibrant emergency red accents (`#d90429`)
- Advanced Backdrop Blur (Glassmorphism)
- Minimalist Typography (Google Fonts 'Roboto')

## 📄 License
This project is for educational and emergency response system demonstration purposes.

---
*Stay Safe, Save Lives.*
