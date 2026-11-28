# CivicSolve – Societal Challenges Crowdsourcing & Collaboration Platform

## About the Project

CivicSolve is a web-based platform that allows people to report local community problems, discuss challenges, vote on issues, and suggest practical solutions.

It helps connect citizens and administrators to improve community problem-solving through collaboration and technology.

## Objectives

- Allow users to report community problems.
- Encourage citizens to collaborate through comments and suggested solutions.
- Allow users to vote on reported problems.
- Help administrators monitor and manage reports.
- Provide analytics through an interactive dashboard.
- Explore AI-assisted problem analysis.

## Technologies Used

| Technology | Purpose |
|---|---|
| HTML | Web page structure |
| CSS | User interface design |
| JavaScript | Frontend functionality |
| Python | Backend programming |
| Flask | REST API development |
| SQLite | Database management |
| Streamlit | Admin dashboard and analytics |
| Gemini API | AI-assisted problem analysis |
| Git and GitHub | Version control |

## Main Features

### User Module
- User registration and login
- Secure authentication
- Submit community problem reports
- Upload problem images
- Explore reported problems
- Search and filter reports
- Vote on problems
- Add comments
- Suggest solutions

### Admin Module
- Admin authentication
- Dashboard statistics
- Report management
- Search and filter reports
- Update report status
- View status history
- Analytics and charts

### AI Assistant
CivicSolve includes an AI assistant integration designed to:
- Suggest a suitable problem category
- Generate a short problem summary
- Suggest practical solutions
- Identify important keywords

Note: Actual Gemini API responses may be temporarily unavailable due to provider-side errors.

## Project Structure

```text
CivicSolve/
│
├── frontend/
│   ├── login.html
│   ├── home.html
│   ├── explore.html
│   ├── report.html
│   ├── problem.html
│   ├── style.css
│   └── script.js
│
└── backend/
    ├── app.py
    ├── auth.py
    ├── database.py
    ├── models.py
    ├── middleware.py
    ├── admin_routes.py
    ├── problem_routes.py
    ├── collaboration_routes.py
    ├── ai_routes.py
    ├── admin_dashboard.py
    ├── ai/
    ├── uploads/
    ├── requirements.txt
    └── civicsolve.db
```

## How to Run the Project

### 1. Start the Backend

Open PowerShell:

```powershell
cd "C:\Users\plaks\OneDrive\Desktop\Civic Solve (3)\Civic Solve\backend"
.\.venv\Scripts\python.exe app.py
```

Backend runs at:

`http://127.0.0.1:5000`

### 2. Start the Frontend

Open another PowerShell terminal:

```powershell
cd "C:\Users\plaks\OneDrive\Desktop\Civic Solve (3)\Civic Solve\frontend"
python -m http.server 5500
```

Open:

`http://localhost:5500/login.html`

### 3. Start the Admin Dashboard

Open another PowerShell terminal:

```powershell
cd "C:\Users\plaks\OneDrive\Desktop\Civic Solve (3)\Civic Solve\backend"
.\.venv\Scripts\python.exe -m streamlit run admin_dashboard.py
```

## Project Workflow

1. Users register and log in.
2. Users submit community problem reports.
3. Reports are stored in the SQLite database.
4. Citizens explore, vote, comment, and suggest solutions.
5. Administrators monitor reports through the Streamlit dashboard.
6. Administrators update report statuses.
7. Status changes are reflected in the frontend.
8. AI-assisted analysis is available when the Gemini API is responding.

## Future Enhancements

- Improve AI analysis availability and reliability.
- Add email notifications.
- Add location-based problem mapping.
- Improve analytics and reporting.
- Introduce more collaboration features.

## Conclusion

CivicSolve provides a collaborative digital platform for identifying and managing community challenges. By combining web technologies, database management, analytics, and AI integration, the project aims to make community problem-solving more accessible and organized.