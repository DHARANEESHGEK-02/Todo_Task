# TaskFlow Pro

TaskFlow Pro is a full-featured task management web application built with Django, Django REST Framework, and Bootstrap 5.

## Features

- User authentication (signup, login, logout, password reset)
- Task CRUD (title, description, status, priority, due date, assignee)
- Project management (group tasks, owner, members)
- Dashboard with task counts, upcoming deadlines, and recent activity
- Analytics page with charts for task completion, tasks per project, and workload per user
- Comments on tasks
- Django Admin for all models
- REST API endpoints for all functionalities

## Stack

- **Backend**: Django 6.0.7 + Django REST Framework 3.17.1
- **Database**: MySQL
- **Frontend**: Django templates with Bootstrap 5 (server-rendered)
- **Authentication**: Django's built-in auth system with JWT (djangorestframework-simplejwt)

## 🌍 Deployment on Render with Neon (PostgreSQL)

TaskFlow Pro is ready to be hosted on **Render** using **Neon** for a serverless PostgreSQL database.

### 1. Database Setup (Neon)
1.  Sign up at [Neon.tech](https://neon.tech).
2.  Create a new project and copy the **Connection String** (PostgreSQL URL).

### 2. Render Deployment
1.  Connect your GitHub repository to [Render](https://render.com).
2.  Create a new **Web Service**.
3.  Configure the following settings:
    *   **Build Command**: `./build.sh`
    *   **Start Command**: `gunicorn core.wsgi`
4.  Add the following **Environment Variables**:
    *   `DEBUG`: `False`
    *   `SECRET_KEY`: (A random long string)
    *   `DATABASE_URL`: (Paste your Neon Connection String here)
    *   `ALLOWED_HOSTS`: `your-app-name.onrender.com`

## 🚀 Local Setup and Run Instructions

Follow these steps to get TaskFlow Pro up and running on your local machine.

### 1. Clone the repository

```bash
git clone <repository_url>
cd taskflow_pro
```

*(Note: Replace `<repository_url>` with the actual repository URL if this project were hosted on Git.)*

### 2. Set up a virtual environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the `taskflow_pro` directory (same level as `manage.py`) and add the following:

```
DEBUG=True
SECRET_KEY=your_secret_key_here  # Generate a strong, unique key
DATABASE_URL=mysql://taskflow_user:taskflow_pass@localhost:3306/taskflow_pro
ALLOWED_HOSTS=localhost,127.0.0.1
```

**Note**: For `SECRET_KEY`, you can generate one using Python:
`python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`

### 5. Database Setup (MySQL)

Ensure MySQL server is running. Create a database and a user for the project:

```sql
CREATE DATABASE IF NOT EXISTS taskflow_pro;
CREATE USER IF NOT EXISTS 'taskflow_user'@'localhost' IDENTIFIED BY 'taskflow_pass';
GRANT ALL PRIVILEGES ON taskflow_pro.* TO 'taskflow_user'@'localhost';
FLUSH PRIVILEGES;
```

### 6. Run Migrations

Apply the database migrations:

```bash
python manage.py migrate
```

### 7. Create a Superuser

Create an administrator account to access the Django Admin panel:

```bash
python manage.py createsuperuser
```

Follow the prompts to set up your superuser credentials.

### 8. Run the Development Server

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`.

### 9. Accessing the API

The REST API endpoints are available under `http://127.0.0.1:8000/api/`.

- Obtain JWT token: `POST /api/token/`
- Refresh JWT token: `POST /api/token/refresh/`
- Projects: `/api/projects/`
- Tasks: `/api/tasks/`
- Comments: `/api/comments/`
- Users: `/api/users/`
- Activities: `/api/activities/`

## Contributing

Feel free to fork the repository, open issues, and submit pull requests.

## License

This project is licensed under the MIT License.
