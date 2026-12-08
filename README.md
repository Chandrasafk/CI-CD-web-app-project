# Flask Task Manager — CI/CD & Cloud Deployment

A Flask task manager application backed by a multi-stage GitLab CI/CD pipeline that lints, tests, builds, and pushes container images to Docker Hub, and deploys to an AWS EC2 instance provisioned with Terraform.

## Tech Stack

* **Application:** Python, Flask, Gunicorn
* **Reverse Proxy:** Nginx
* **Testing & Linting:** `pytest`, `flake8`
* **Containers:** Docker, Docker Compose, Docker Hub
* **CI/CD:** GitLab CI/CD
* **Infrastructure & Hosting:** Terraform, AWS EC2

## Architecture Overview

1. **Application Layer:** A Flask web application serving task management functionality, run behind **Gunicorn** as a production WSGI server.
2. **Reverse Proxy Layer:** **Nginx** listens on external HTTP/HTTPS ports and forwards traffic to Gunicorn.
3. **Infrastructure Layer:** **Terraform** provisions and manages the AWS EC2 instance, security groups, and supporting network resources.
4. **Runtime & Deployment:** **Docker** packages the application, and **Docker Compose** orchestrates the service containers on the EC2 host.

## CI/CD Pipeline

The pipeline runs automatically on pushes to the `main` branch and consists of the following stages:

1. **Lint (`flake8`):** Checks code style and formatting across the Python codebase to catch syntax and style issues early.
2. **Test (`pytest`):** Runs the automated test suite to verify application behavior before building artifacts.
3. **Build & Push:** Builds the Docker image and pushes it to Docker Hub.
4. **Deploy:** Connects to the Terraform-provisioned AWS EC2 instance, pulls the updated image, and restarts the stack with Docker Compose so Gunicorn and Nginx serve the new release.

### Required CI/CD Variables & Secrets

Configure these in **GitLab → Settings → CI/CD → Variables** (mark sensitive values as *Masked* / *Protected* as appropriate):

* `DOCKERHUB_USERNAME` / `DOCKERHUB_TOKEN`: Credentials for pushing images to Docker Hub.
* `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / `AWS_DEFAULT_REGION`: Credentials and region used by Terraform / AWS access.
* `EC2_HOST` / `EC2_USER` / `EC2_SSH_PRIVATE_KEY`: Target host details and SSH key for deploying to EC2.
* Any application-specific runtime variables (e.g., `FLASK_ENV`, `SECRET_KEY`, database connection string).

## Project Structure

```text
.
├── .gitlab-ci.yml          # GitLab CI/CD pipeline stages and jobs
├── Dockerfile              # Container image definition for the Flask + Gunicorn app
├── docker-compose.yml      # Service definitions for app and Nginx
├── nginx/                  # Nginx reverse proxy configuration
├── terraform/              # Terraform IaC definitions for AWS EC2
├── tests/                  # Automated pytest test suite
└── README.md
```

## Running the Entire Project (End-to-End)

Follow these steps to spin up the cloud infrastructure, configure the CI/CD pipeline, and deploy the full application stack from scratch.

### Prerequisites

* **AWS Account** with an IAM user/role that has permissions to create EC2 instances, key pairs, and security groups
* **Terraform** (`>= 1.5`) and **AWS CLI** configured locally (`aws configure`)
* **Docker** and **Docker Compose** installed locally (for testing containers)
* **Docker Hub Account** (with an access token)
* **GitLab Repository** with GitLab CI/CD runners enabled

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd <your-repository-directory>
```

### Step 2: Provision AWS Infrastructure with Terraform

1. Navigate to the Terraform directory and initialize the providers:
   ```bash
   cd terraform
   terraform init
   ```
2. Review the execution plan and apply the infrastructure:
   ```bash
   terraform plan
   terraform apply
   ```
3. Note the **EC2 public IP / DNS** output by Terraform. Ensure Docker and Docker Compose are installed on the EC2 instance (either via Terraform `user_data` or by SSHing into the instance).
4. Return to the project root:
   ```bash
   cd ..
   ```

### Step 3: Configure GitLab CI/CD Variables

In your GitLab project, go to **Settings → CI/CD → Variables** and add:

* `DOCKERHUB_USERNAME` — Your Docker Hub username
* `DOCKERHUB_TOKEN` — Your Docker Hub personal access token
* `EC2_HOST` — The public IP or DNS of the EC2 instance created in Step 2
* `EC2_USER` — SSH user for the EC2 instance (e.g., `ubuntu` or `ec2-user`)
* `EC2_SSH_PRIVATE_KEY` — Private SSH key matching the key pair assigned to the EC2 instance
* Any required Flask runtime secrets (e.g., `SECRET_KEY`, database URL)

### Step 4: Trigger the CI/CD Pipeline & Deploy

1. Verify your changes locally with linting, tests, and Docker Compose:
   ```bash
   flake8
   pytest
   docker compose up --build -d
   docker compose down
   ```
2. Push your code to the `main` branch:
   ```bash
   git add .
   git commit -m "Deploy Flask task manager"
   git push origin main
   ```
3. Open **Build → Pipelines** in GitLab to monitor the **Lint → Test → Build & Push → Deploy** stages.
4. Once the `deploy` job succeeds, open `http://<EC2_HOST>` in your browser to access the running application through Nginx and Gunicorn.

### Step 5: Tear Down Cloud Resources (Optional)

To avoid ongoing AWS charges when you are done testing:

```bash
cd terraform
terraform destroy
```

## Local Development Only

If you only want to run the app on your local machine without AWS or GitLab:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run locally with Flask's dev server
flask run --debug

# Or run the full Gunicorn + Nginx container stack locally
docker compose up --build
```
