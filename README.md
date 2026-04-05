
# Labour Management System

A comprehensive **Labour Management System** built with **FastAPI** (backend) and **Tailwind CSS** (frontend). It enables three user roles:

- **Admin**: Full control – manage users, view all jobs, create other admins, monitor revenue.
- **Worker**: Post service offers, manage hired jobs, track earnings, update job status (start/complete).
- **Client**: Browse available workers, hire, track job progress, make payments.

After a client pays for a completed job, the same worker is automatically **re‑listed** as available for hire, making repeat business seamless.

---

## 🚀 Features

### General
- JWT authentication (session‑based, separate per browser tab)
- Responsive modern UI with Tailwind CSS
- Real‑time job status updates (pending → accepted → in_progress → completed → paid)
- Toast notifications for all actions
- Star rating display for workers

### Admin
- Dashboard with user & revenue statistics
- View all users (workers, clients, admins)
- Block/unblock users, delete accounts
- Create new admin users
- View all jobs with status and amounts
- Revenue chart (10% commission on every paid job)

### Worker
- Post service offers (title, description, location, hours, hourly rate, category)
- View all your offers with current status
- See hired jobs (accepted by clients)
- Start / complete a job
- Dashboard: total earned, hours worked, rating
- Auto‑relisted after client payment (clone of the completed offer)

### Client
- Browse available workers (only pending offers not yet hired)
- Hire a worker with one click
- Track hired jobs with visual status timeline
- Pay for completed jobs (90% goes to worker, 10% admin commission)
- Dashboard: total hires, completed jobs, total spent

---

## 🛠️ Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | FastAPI, SQLAlchemy, SQLite         |
| Auth        | JWT (python-jose), passlib          |
| Frontend    | HTML5, Tailwind CSS, JavaScript     |
| Icons       | Font Awesome 6                      |
| Charts      | Chart.js (admin revenue)            |

---

## 📦 Installation

### Prerequisites
- Python 3.10+
- pip
- Git (optional)

### Steps

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/labour-management.git
cd labour-management
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables** (create a `.env` file)
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./labour_management.db
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

5. **Initialise the database and seed data**
```bash
# Create tables (run the app once, then Ctrl+C)
python run.py
# Press Ctrl+C after "Application startup complete"

# Create admin user
python create_admin.py

# Create job categories (Plumbing, Electrical, etc.)
python create_categories.py
```

6. **Run the application**
```bash
python run.py
```

7. **Open your browser**
- Visit `http://localhost:8000`

---

## 👤 Default Admin Credentials

| Username | Password |
|----------|----------|
| admin    | admin123 |

---

## 🧪 How to Use (User Workflows)

### 1. Register as a Worker or Client
- Click **Register** on the homepage.
- Select **Worker** or **Client**.
- Fill in the form and submit.
- Log in with your new credentials.

### 2. Worker – Post a Service
- Log in as **Worker**.
- Click **Post Service**.
- Enter title, description, location, hours, hourly rate, and category.
- Submit → your offer appears in **"Available Workers"** for clients.

### 3. Client – Hire a Worker
- Log in as **Client**.
- Click **Find Workers**.
- Browse available offers and click **Hire**.
- The job moves to **"My Hires"** with status `accepted`.

### 4. Worker – Start / Complete a Job
- Worker logs in → **My Jobs**.
- Click **Start Job** (status becomes `in_progress`).
- After finishing, click **Complete Job** (status becomes `completed`).

### 5. Client – Pay for Completed Job
- Client → **My Hires**.
- Find the completed job and click **Pay Now**.
- Payment is simulated (any transaction ID works).
- After payment:
  - Job status becomes `paid`.
  - A **new pending offer** is automatically created for the same worker (so they become available again).

### 6. Admin – Manage System
- Log in as **admin** (admin/admin123).
- **Dashboard**: view overall stats and revenue chart.
- **Users**: block/unblock or delete users.
- **Jobs**: see all jobs across the system.
- **Create Admin**: add another admin user.

---

## 🔌 API Endpoints (Selected)

| Method | Endpoint                        | Role      | Description                     |
|--------|--------------------------------|-----------|---------------------------------|
| POST   | `/auth/register`               | public    | Register worker/client          |
| POST   | `/auth/login`                  | public    | Login, get JWT token            |
| GET    | `/admin/dashboard/stats`       | admin     | Admin statistics                |
| GET    | `/admin/users`                 | admin     | List all users                  |
| PUT    | `/admin/users/{id}/block`      | admin     | Block a user                    |
| DELETE | `/admin/users/{id}`            | admin     | Delete user                     |
| POST   | `/admin/users/admin`           | admin     | Create another admin            |
| GET    | `/admin/jobs`                  | admin     | View all jobs                   |
| POST   | `/worker/job-offers`           | worker    | Create a service offer          |
| GET    | `/worker/my-offers`            | worker    | List own offers                 |
| PUT    | `/worker/jobs/{id}/start`      | worker    | Start a hired job               |
| PUT    | `/worker/jobs/{id}/complete`   | worker    | Complete a job                  |
| GET    | `/client/available-workers`    | client    | List pending offers             |
| POST   | `/client/jobs/{id}/hire`       | client    | Hire a worker                   |
| GET    | `/client/my-hires`             | client    | List all hired jobs             |
| POST   | `/client/jobs/{id}/pay`        | client    | Pay for a completed job         |

Full API documentation available at `http://localhost:8000/docs` (Swagger UI).

---

## 🗂️ Project Structure

```
labour-management/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── admin.py
│   │   ├── worker.py
│   │   ├── client.py
│   │   └── common.py
│   └── templates/
│       └── base.html
├── static/               (optional, for custom CSS/JS)
├── requirements.txt
├── .env
├── create_admin.py
├── create_categories.py
├── run.py
└── README.md
```

---

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

---

## 📄 License

[MIT](https://choosealicense.com/licenses/mit/)

---

## 🙏 Acknowledgements

- [FastAPI](https://fastapi.tiangolo.com/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Chart.js](https://www.chartjs.org/)
- [Font Awesome](https://fontawesome.com/)

---

## 📧 Contact

For questions or support, please open an issue on GitHub.
```
