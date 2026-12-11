
# Task Manager API – DevOps Learning Project

A personal DevOps learning project developed to build practical experience with modern DevOps tools, automation and software delivery practices.

The project demonstrates how to build, test, containerize and scan a Python API using common DevOps tools and practices.

## Project Overview

This project is a Task Manager API built with FastAPI.

The API allows users to:
- Retrieve all tasks
- Create new tasks
- Delete existing tasks
- Check API health

The project combines application development with automated testing, Docker containerization, CI/CD and vulnerability scanning.

## Technologies Used

- Python 3.12
- FastAPI
- SQLite
- SQLAlchemy
- Pytest
- Git and GitHub
- GitHub Actions
- Docker
- Docker Hub
- Docker Scout
- Ansible
- OpenShift
- Splunk Enterprise

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| GET | `/tasks` | Retrieve all tasks |
| POST | `/tasks` | Create a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

Interactive API documentation is available at `/docs` when the application is running.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/PythonJuniorDev/mini-devops-project.git
cd mini-devops-project
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the environment:

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the API

```bash
python -m uvicorn app.main:app --reload
```

The API is available at:

- API: http://127.0.0.1:8000
- Interactive documentation: http://127.0.0.1:8000/docs

## Testing

The project uses Pytest for automated testing.

The test suite currently contains 8 tests.

Tests use a separate in-memory SQLite database to avoid modifying the application database during testing.

Run the tests with:

```bash
pytest
```

## Docker

The application can be packaged and run as a Docker container.

### Build the Docker image

```bash
docker build -t mini-devops-api .
```

### Run the container

```bash
docker run -d -p 8000:8000 --name mini-devops-container mini-devops-api
```

The API is then available at:

http://localhost:8000

### Database Persistence

The SQLite database is stored at `/app/data/tasks.db` inside the container.

The database location is configured through the `DATABASE_URL` environment variable in the Dockerfile:

```dockerfile
ENV DATABASE_URL=sqlite:////app/data/tasks.db
```

The Dockerfile creates the `/app/data` directory, but does not automatically configure a Docker named volume.

To persist database data beyond the container's lifecycle, a Docker named volume can be mounted at `/app/data`:

```bash
docker run -d \
  -p 8000:8000 \
  -v task-data:/app/data \
  --name mini-devops-container \
  mini-devops-api
```

This keeps the database data when the container is removed and recreated, as long as the named volume is retained.

## Ansible – Configuration Management

The project includes a basic introduction to Ansible for configuration management and automation.

Ansible was executed using a Docker container, without requiring a separate Linux installation.

The implementation includes:

- `ansible/inventory.ini` – Defines the target host group.
- `ansible/setup.yml` – Defines the configuration tasks.

The playbook was tested using a temporary Docker container.

The exercise demonstrated how Ansible can:
- Use an inventory to identify target machines.
- Execute tasks defined in a YAML playbook.
- Install software packages using the package module.

The exercise also introduced the concept of idempotent configuration, where Ansible aims to avoid unnecessary changes when the desired state is already present.

The current exercise runs against localhost inside the Ansible container. It does not configure an external server or deploy the Task Manager API.

Ansible is not integrated into the existing GitHub Actions pipeline.

This exercise provides a foundation for understanding configuration management and how server setup can be automated.

## OpenShift – Container Deployment

The project includes an introductory OpenShift deployment configuration for the Task Manager API.

The implementation includes:

- `openshift/deployment.yaml` – Defines the application Deployment, container image, replica count and environment variables.
- `openshift/service.yaml` – Defines internal network access to the application.
- `openshift/route.yaml` – Defines external HTTPS access through an OpenShift Route.
- `openshift/README.md` – Documents the OpenShift configuration.

The configuration references the Docker image published to Docker Hub:

`miriamdev/mini-devops-api:latest`

The intended deployment flow is:

1. OpenShift retrieves the container image from Docker Hub.
2. The Deployment manages the application Pod.
3. The Service provides internal network access.
4. The Route defines external HTTPS access to the application.

The YAML syntax of all three manifests was checked locally using Python and PyYAML.

The manifests have not been deployed to a running OpenShift cluster. Their runtime behavior, networking and HTTPS configuration have therefore not been tested.

The SQLite database also requires persistent storage configuration for a production deployment.

This exercise provides an introduction to container deployment and application management using OpenShift resources.

## CI/CD Pipeline

The project uses GitHub Actions to automate testing, Docker image building, vulnerability scanning and publishing.

The workflow runs on:

- Pushes to the `main` branch
- Pull requests targeting the `main` branch

### Pipeline Steps

1. Check out the repository.
2. Set up Python 3.12.
3. Install project dependencies.
4. Run automated tests with Pytest.
5. Build the Docker image.
6. On pushes to `main`, validate the Docker Hub username.
7. On pushes to `main`, authenticate with Docker Hub.
8. Scan the Docker image with Docker Scout.
9. Block the pipeline if Critical vulnerabilities are found.
10. Tag and publish the Docker image to Docker Hub if the checks succeed.

Docker Hub username validation, authentication, vulnerability scanning and image publishing are only performed on pushes to `main`, not on pull requests.

### Vulnerability Handling

The pipeline uses a risk-based approach to vulnerability handling.

| Severity | Pipeline behaviour |
|---|---|
| Critical | Blocks the pipeline |
| High | Reported, but does not block the pipeline |
| Medium | Not included in the current scan configuration |
| Low | Not included in the current scan configuration |

The first Docker Scout scan reports High and Critical vulnerabilities without blocking the pipeline based on those findings.

A second scan checks Critical vulnerabilities and uses `exit-code: true` to block the pipeline when Critical findings are detected.

High vulnerabilities therefore remain visible in the scan output and require review, even when the pipeline succeeds.

There is currently no automatic integration with an external security team or ticketing system.

### Daily Security Scan

A scheduled GitHub Actions workflow runs daily at 06:00 UTC and can also be triggered manually.

The workflow builds a fresh Docker image from the repository's Dockerfile and scans it using Docker Scout.

The scan applies the same vulnerability policy as the CI pipeline: Critical vulnerabilities cause the scan to fail, while High vulnerabilities are reported but do not cause it to fail. Medium and Low vulnerabilities are excluded from the scan configuration.

The daily rebuild allows the image to incorporate available updates to the base image and system packages. Python dependency updates depend on the version constraints defined in `requirements.txt`.

In a professional environment, scan findings would be reviewed regularly, with available security updates assessed and remediation tracked by the responsible engineering or security team.

The daily security scan runs as a separate GitHub Actions workflow, independent of the regular CI pipeline.

## Security

Security is considered throughout the project.

Implemented measures include:

- A `.gitignore` file to exclude sensitive and unnecessary files from Git tracking.
- GitHub Secrets for storing Docker Hub credentials.
- Limited GitHub Actions workflow permissions using `contents: read`.
- Docker Scout for image vulnerability scanning.
- A pipeline gate that blocks Critical vulnerabilities.
- Reporting of High vulnerabilities without automatically blocking the pipeline.
- Dependabot for automated Docker and Python dependency update checks, with pull requests for available updates.

### Docker Image Security Updates

The Dockerfile uses the official `python:3.12-slim` base image.

During the Docker build, the following Debian packages are installed or updated to the versions available from the configured package repositories:

- `zlib1g`
- `libc6`

This is intended to include available package updates, but does not guarantee that all known vulnerabilities are resolved.

### Credential Management

A Docker Hub personal access token with Read & Write permissions is used by GitHub Actions to authenticate with Docker Hub and publish the image.

The credentials are stored as GitHub repository secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

Credentials are not hardcoded in the application or workflow.

## Splunk Monitoring

The project uses **Splunk Enterprise** for application log monitoring and analysis.

The FastAPI application forwards log events generated by the `task-manager` logger to Splunk using the **HTTP Event Collector (HEC)**.

### Logging Architecture

The logging implementation uses Python's built-in logging module and a custom `SplunkHECHandler`.

The logging flow works as follows:

1. The FastAPI application generates log events.
2. The Python logging system passes these events to the custom Splunk HEC handler.
3. The handler places events in a thread-safe, in-memory queue.
4. A background thread processes the queue and sends events to Splunk using HTTP POST requests.
5. Splunk receives and indexes the events through its HTTP Event Collector.

The implementation uses:
- Python's built-in `logging` module.
- A custom `SplunkHECHandler`.
- A background thread for log delivery.
- A bounded queue with a maximum capacity of 1,000 events.
- JSON-formatted events.
- An HEC token supplied through an environment variable.

### Log Levels

The logging handler supports three log levels:

| Level | Purpose |
|---|---|
| INFO | Normal application activity, such as health checks and task operations |
| WARNING | Unexpected situations, such as requests for tasks that do not exist |
| ERROR | Supported by the logging handler and tested separately using a temporary test message |

INFO and WARNING events are currently generated by the application.

### Splunk Dashboard

A private dashboard named **Task Manager API Monitoring** was created using Splunk Dashboard Studio.

The dashboard contains three panels:

- **Log Levels Distribution:** Displays the distribution of INFO, WARNING and ERROR events.
- **Total Log Events:** Displays the total number of collected log events.
- **Recent Application Events:** Shows recent application log messages.

The ERROR log level was verified using a temporary test message and is supported by the logging handler. The application does not currently generate regular ERROR log events.

The dashboard provides an overview of application activity and helps with basic troubleshooting.


### Configuration

The Splunk HEC token is read from the `SPLUNK_HEC_TOKEN` environment variable.

The default HEC endpoint is `http://localhost:8088/services/collector/event`.

The endpoint can be overridden using the `SPLUNK_HEC_URL` environment variable.

The HEC token is not hardcoded in the application source code and is not part of the GitHub Actions pipeline.

For this local learning exercise, HEC communication uses HTTP with SSL disabled in the local Splunk configuration.

This setup is intended for local development only. Production environments should use HTTPS with properly configured TLS certificates.

### Limitations and Design Decisions

The current implementation is designed for learning and local development, not production-grade log delivery.

It has two known limitations:

1. **No automatic retry:** If a request to Splunk fails, the event is discarded and is not automatically sent again.
2. **Limited queue capacity:** The in-memory queue can hold up to 1,000 events. If it is full, new events are discarded.

These design choices keep the implementation relatively simple while demonstrating asynchronous log forwarding.

The background thread separates network communication from API request handling. The bounded queue limits memory usage, and non-blocking queue operations prevent the application from waiting for queue space.

For production environments, a more robust solution would require persistent buffering, retry mechanisms, monitoring of failed deliveries and secure HTTPS communication.

### Verification

The Splunk integration was tested locally by:

1. Sending a test event directly to the HEC endpoint.
2. Starting the FastAPI application with the HEC token configured.
3. Calling the `/health` endpoint.
4. Confirming that the `Health check requested` event appeared in Splunk.
5. Temporarily generating INFO, WARNING and ERROR test events and confirming that they appeared in Splunk. The temporary test statements were removed afterwards.
6. Confirming that application events appeared in the monitoring dashboard.

The existing automated test suite was also executed successfully, with 8 tests passing.

Splunk is a separate local monitoring integration and is not part of the existing GitHub Actions CI/CD workflow.

## DevOps Lifecycle

This project explores several stages of the DevOps lifecycle:

1. Plan – Define project goals and requirements.
2. Code – Develop the FastAPI application.
3. Version Control – Track changes using Git and GitHub.
4. Build – Create a Docker image.
5. Test – Run automated tests with Pytest.
6. Security – Scan the Docker image with Docker Scout.
7. Configure – Explore configuration management using Ansible.
8. Deploy – Publish the Docker image to Docker Hub and prepare OpenShift deployment manifests.
9. Operate and Improve – Monitor application logs using Splunk and analyze application activity.

## AI Usage

AI tools were used extensively throughout this project as a development and learning assistant.

AI assistance included:

- Writing and reviewing application code.
- Creating and troubleshooting configuration files.
- Setting up and understanding CI/CD workflows.
- Exploring Docker, Ansible, OpenShift and Splunk.
- Understanding DevOps concepts and technical terminology.
- Writing and improving project documentation.

AI-generated suggestions and implementations were reviewed and discussed throughout the project. Technical decisions were questioned and explored to improve understanding, and changes were tested where applicable before being incorporated.

This project serves as a learning exercise to develop the knowledge and skills needed to work more independently with these technologies.

## Project Status

The project currently contains the following implementations and practical exercises:

- A working FastAPI Task Manager API.
- SQLite database integration.
- Automated tests with Pytest (8 tests).
- Docker containerization.
- Docker named-volume persistence exercise.
- GitHub Actions CI/CD pipeline.
- Docker Scout vulnerability scanning.
- Docker Hub image publishing.
- Dependabot dependency update checks.
- Basic Ansible configuration management exercise using Docker.
- OpenShift Deployment, Service and Route configuration examples.
- Local YAML syntax validation for the OpenShift manifests.
- Splunk Enterprise application log monitoring using HTTP Event Collector (HEC).
- Splunk Dashboard Studio monitoring dashboard for application log analysis.

The OpenShift manifests have not been deployed to a running OpenShift cluster and have only been validated for YAML syntax.

The project is an ongoing learning exercise. Future learning goals will also include metrics-based monitoring, Linux administration and Agile/Scrum practices.

## Roadmap

Potential future improvements:

- Linux administration
- Metrics-based monitoring
- Further Agile and Scrum practice
- Further Ansible practice with remote server configuration
- Further security improvements

## Documentation

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Docker Documentation](https://docs.docker.com/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Scout Documentation](https://docs.docker.com/scout/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Ansible Documentation](https://docs.ansible.com/)
- [OpenShift Documentation](https://docs.openshift.com/)
- [Splunk HTTP Event Collector Documentation](https://docs.splunk.com/Documentation/Splunk/latest/Data/UsetheHTTPEventCollector)
- [Splunk Dashboard Studio Documentation](https://help.splunk.com/en/splunk-enterprise/create-dashboards-and-reports/dashboard-studio/10.0/introduction-to-splunk-dashboard-studio/what-is-splunk-dashboard-studio)
