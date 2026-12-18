# StudentHub — 3-Tier Student Management System

A beginner-friendly, containerised Student Management System created as a DevOps semester project. The application is split into three independent tiers and can be built and run with Docker Compose.

## 1. Architecture

```text
                      Browser
                         |
                         | HTTP :8088
                         v
              +-----------------------+
              | Presentation Tier     |
              | Nginx + HTML/CSS/JS   |
              | Docker: frontend      |
              +-----------------------+
                         |
                         | /api/* (internal network)
                         v
              +-----------------------+
              | Application Tier      |
              | Python Flask REST API |
              | Docker: backend       |
              +-----------------------+
                         |
                         | MySQL :3306 (internal only)
                         v
              +-----------------------+
              | Data Tier              |
              | MySQL 8                |
              | Docker: db             |
              +-----------------------+

     Optional test tooling: Selenium Standalone Chrome
     Jenkins runs the pipeline on the EC2 host.
```

### Technologies

- **Frontend:** HTML5, CSS3 and vanilla JavaScript, served by Nginx.
- **Backend:** Python Flask REST API with CRUD endpoints.
- **Database:** MySQL 8 with a persistent Docker named volume.
- **Containerization:** Docker and Docker Compose.
- **Automated browser test:** Selenium Standalone Chrome (optional Compose profile).
- **CI/CD:** Jenkins pipeline defined in `Jenkinsfile`.

## 2. Features

- View all student records.
- Add a student.
- Edit a student.
- Delete a student.
- Search by student name, email or course.
- Dashboard counts for students and unique courses.
- Backend validation and duplicate-email handling.
- Database health endpoint at `/api/health`.

The project is a classroom/demo application. It does not implement user login, roles or production-grade access control.

## 3. Project structure

```text
student-management-devops/
├── backend/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
├── database/
│   └── init.sql
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   └── test_selenium.py
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Jenkinsfile
└── README.md
```

## 4. Run locally or on an Ubuntu EC2 instance

Prerequisites: Ubuntu, Git, Docker Engine and the Docker Compose plugin.

1. Clone your GitHub repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/student-management-devops.git
   cd student-management-devops
   ```

2. Create your local environment file:

   ```bash
   cp .env.example .env
   ```

3. Validate the Compose file:

   ```bash
   docker compose config -q
   ```

4. Build and start the three tiers:

   ```bash
   docker compose up -d --build
   ```

5. Check the containers and application/database health:

   ```bash
   docker compose ps
   curl http://localhost:8088/api/health
   ```

6. Open the application:

   ```text
   http://EC2_PUBLIC_IP:8088
   ```

   In the EC2 Security Group, allow inbound TCP port **8088** from your own public IP for the demo. Do not expose the MySQL port; it is deliberately not published to the host.

## 5. Run Selenium manually

Start the optional Selenium container profile:

```bash
docker compose --profile testing up -d --build
```

Check Selenium Grid:

```bash
curl http://127.0.0.1:4444/status
```

Run the test from the EC2 host (Python 3 and pip/venv must be installed):

```bash
python3 -m venv .venv
.venv/bin/pip install selenium==4.27.1
APP_URL=http://host.docker.internal:8088 \
SELENIUM_REMOTE_URL=http://127.0.0.1:4444/wd/hub \
.venv/bin/python tests/test_selenium.py
```

The test opens the dashboard in Chrome, adds a uniquely named demo student and confirms that the new record appears in the table.

## 6. Jenkins CI/CD pipeline

The `Jenkinsfile` contains these stages:

1. Checkout source code from GitHub.
2. Validate Docker Compose configuration.
3. Build and deploy the frontend, backend and database containers; also start Selenium.
4. Check the application and database health endpoint.
5. Run the Selenium browser test.

For an EC2 Jenkins controller/agent:

- Install Jenkins and the Git/Pipeline plugins.
- Install Docker Engine and the Compose plugin on the same EC2 host.
- Give the Jenkins service account access to Docker (for a classroom lab, add `jenkins` to the `docker` group and restart Jenkins). Docker group access is effectively root-level access, so use this only on a trusted lab machine.
- Ensure `python3`, `python3-venv`, `curl` and `git` are installed.
- Create a Jenkins **Pipeline** job.
- Select **Pipeline script from SCM** → **Git**.
- Set your repository URL, branch `*/main`, and Script Path `Jenkinsfile`.
- Save and click **Build Now**.

The pipeline expects ports 8088 and 4444 to be available on the EC2 host. Do not run a second copy of this Compose project at the same time. The Selenium host port is bound to `127.0.0.1`, not the public network.

## 7. Useful commands

```bash
# Current service status
docker compose ps

# Follow all service logs
docker compose logs -f

# Backend logs only
docker compose logs -f backend

# Restart the application
docker compose restart

# Stop containers (keeps MySQL data)
docker compose down

# Stop containers AND permanently delete the MySQL data volume
# WARNING: this deletes saved student records.
docker compose down -v
```

## 8. Troubleshooting

- **Browser cannot open the app:** confirm EC2 is running, port 8088 is allowed from your IP, and `docker compose ps` shows the frontend as healthy.
- **API/database unavailable:** inspect `docker compose logs db backend`; wait for the MySQL health check to pass.
- **Port already allocated:** stop the older project/container using port 8088 or change `APP_PORT` in `.env` and update the Jenkinsfile/test URL accordingly.
- **Selenium cannot reach the app:** use `APP_URL=http://host.docker.internal:8088` for the browser running inside the Selenium container. Keep Selenium's published host port bound to localhost.
- **Database schema changes do not appear:** MySQL init scripts run only when the data directory is first created. Back up data before considering `docker compose down -v`; that command deletes the database volume.

## 9. Security notes

- `.env` is excluded by `.gitignore`; never commit real passwords, private keys or cloud credentials.
- Change the example database passwords in `.env` before using this outside a temporary classroom demonstration.
- MySQL is not published on a public host port.
- Restrict EC2 inbound access to your own IP where possible. Do not expose Jenkins or Selenium publicly without appropriate access controls.
- This is an academic demo, not a production-ready system.
- Automated CI/CD pipeline integrated with Jenkins.
