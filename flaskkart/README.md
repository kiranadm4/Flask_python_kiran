# FlaskKart — Flask e-commerce learning project

## Features
- Product catalogue, product detail and name search
- Registration/login with password hashing
- Session-based shopping cart and quantity updates
- Demo checkout that records an order and decrements stock
- Health endpoint at `/health`
- SQLite by default; PostgreSQL connection supported with `DATABASE_URL`
- Docker and Gunicorn support

> This is a learning MVP, not a production-ready marketplace. It has no real payment gateway, CSRF protection, admin authorization, order-history UI, image upload, email verification, rate limiting or production migration workflow. Do not collect real customer/payment data.

## 1. Local run (Ubuntu/macOS)
Install Python 3.12+ and Git. Then:
```bash
unzip flaskkart.zip
cd flaskkart
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Open `http://127.0.0.1:5000`. Sample products are inserted automatically.

Windows PowerShell activation:
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

## 2. Docker run
Install Docker Engine and the Docker Compose plugin:
```bash
docker compose up --build -d
docker compose ps
docker compose logs -f web
```
Open `http://localhost:8000`.
Stop:
```bash
docker compose down
```
The named volume retains the SQLite database. For a disposable reset only:
```bash
docker compose down -v
```

## 3. AWS EC2 deployment (learning / single-instance)
1. In AWS Console, choose EC2 → Launch instance.
2. Select Ubuntu Server 24.04 LTS, a small instance such as `t3.micro` if eligible for your account/free-tier offer, and create/select a key pair.
3. Create a security group with inbound SSH TCP 22 restricted to **your public IP only**, and HTTP TCP 80 from the internet. Do not expose 5000 or 8000 publicly.
4. Connect:
```bash
ssh -i your-key.pem ubuntu@EC2_PUBLIC_IP
```
5. Install Docker:
```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
newgrp docker
```
6. Copy the project to EC2 (from your laptop, run in the project parent directory):
```bash
scp -i your-key.pem -r flaskkart ubuntu@EC2_PUBLIC_IP:/home/ubuntu/
```
7. On EC2:
```bash
cd ~/flaskkart
cp .env.example .env
nano .env
```
Set a long random `SECRET_KEY`. For this learning deployment SQLite is used inside a Docker volume. Then:
```bash
docker compose up --build -d
docker compose ps
docker compose logs -f web
```
8. Add Nginx on the host:
```bash
sudo apt install -y nginx
sudo tee /etc/nginx/sites-available/flaskkart <<'EOF'
server {
    listen 80;
    server_name _;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF
sudo ln -s /etc/nginx/sites-available/flaskkart /etc/nginx/sites-enabled/flaskkart
sudo nginx -t
sudo systemctl reload nginx
```
9. Browse `http://EC2_PUBLIC_IP`. Check `http://EC2_PUBLIC_IP/health`.

## 4. AWS production evolution
For a real public service, do not keep the learning setup unchanged:
- Put EC2 instances in private subnets behind an Application Load Balancer (ALB).
- Use Amazon RDS PostgreSQL in private subnets; configure backups and Multi-AZ as appropriate.
- Store product images in private S3 and serve via CloudFront; use presigned uploads where appropriate.
- Use ACM certificates for HTTPS on the ALB and Route 53 for DNS.
- Store secrets in AWS Secrets Manager or SSM Parameter Store; attach an IAM instance role rather than static AWS keys.
- Send application/system logs and metrics to CloudWatch; configure alarms.
- Use Auto Scaling, health checks, backups, patching and a CI/CD pipeline.
- Add CSRF protection, secure cookies, input validation, rate limiting, authorization tests, database migrations (Alembic/Flask-Migrate), and a real PCI-compliant payment provider integration before handling payments.

## 5. Useful commands
```bash
docker compose ps
docker compose logs -f web
docker compose restart web
docker compose down
sudo nginx -t
sudo systemctl status nginx
curl -i http://localhost:8000/health
```

## 6. Troubleshooting
- Website timeout: verify EC2 is running, route/internet gateway, and security group port 80.
- Nginx 502: check `docker compose ps`, logs, and whether host port 8000 is listening.
- App error: `docker compose logs -f web`.
- Database reset: do not delete the Docker volume unless you intentionally want to erase demo data.
- SSH failure: verify key file permissions and that inbound port 22 is restricted to your current IP.



Update document: 
Sure. I’ll explain the **FlaskKart e-commerce project from the beginning, in the same detailed, step-by-step style as the first explanation**—including what each component does, why we use it, how the application works, and how everything connects on AWS.

# **1. Project overview – FlaskKart e-commerce application**

We have created a simple e-commerce application similar to Flipkart using Python Flask.

The application supports:

- User registration and login.
- Viewing available products.
- Searching for products.
- Viewing individual product details.
- Adding products to a shopping cart.
- Updating the cart.
- Placing a demo order.
- Health-check endpoint.

[Creá tu tienda online y página web en Argentina con IA, gestión empresarial y Wishopai Punto de Venta incluidos | Wishopai](https://images.openai.com/static-rsc-4/ZBhQJt2TWMVf5Y7C2v9HVt0_iQHSXSoiT54Cm3Oxw1QxIzJqYJ7pyg8kk_c8nisyszWZ-Z1xayAcD3aJwnGeLYJ7AJaU3W-xIMZegrpxYw-hP1GkAqydU2tmRmGPeiS1v683iMVgk3Epa7VEeaWDAHOb4mAXkXI4vvHo1Qs3oGE?purpose=inline)

[Checkout Payment Page :: Behance](https://images.openai.com/static-rsc-4/2rYV5c7ohVbPIOejdl1sGGQUg5JdaI7ykmKMnf6-ay4rqoPsjYMVQeLf1Mv-GbcCFW5n5IljmrJ_gndOasVGVA6liCE4IErxMVd_vJDc8DiC-11k_AEc1tbyHpY9JxrWTiIhyiZOOgWLTlMgV0Sd2fZiwq_CU4zqkJvw31n0Sws?purpose=inline)

[Shopcart - Ecommerce Web Design for Electronics Stores by Musemind on Dribbble](https://images.openai.com/static-rsc-4/K33TD32yHTGnvz2_495HXGLVPKb6uS609-3ZYtPARSN0Fr_J8jjvXRNM6Fxw9T0Y_pplErlrp-wbHUTuGVi39dZD7jxse3QIqyXMYSTJ9mOeAZU6n_cQ5oY5huY1geiE2jrCqi1N4OYKEtxt3vlbBsoR4ajhPrg8qGCXyLhC318?purpose=inline)

["TECHMART" Electronics eCommerce Product Listing Concept by Irakli Pertenava on Dribbble](https://images.openai.com/static-rsc-4/LuPt1gIuIWrUeEXlt3eSqIgfrr5IHf3qF0pCE6SaRzh4AO7bc-r0hAc27QUaTj02s4KRgbEY_OO2XruX-rC7GlG_t_3lDmBkUTrZNbk1sHcZPFcNxg6b7aePLvY5TZpUOcliDmGmTbl9PYLfZsvd7W0VUNiP8hjudA-XJmDJTuw?purpose=inline)

11

**Technology stack**

| Component               | Technology        | Purpose                          |
| ----------------------- | ----------------- | -------------------------------- |
| Programming language    | Python            | Application development          |
| Web framework           | Flask             | Build web application            |
| Frontend                | HTML, CSS, Jinja2 | User interface                   |
| Database                | SQLite            | Store users, products and orders |
| Application server      | Gunicorn          | Run Flask application            |
| Containerization        | Docker            | Package application              |
| Container orchestration | Docker Compose    | Run containers                   |
| Web server              | Nginx             | Reverse proxy                    |
| Cloud                   | AWS EC2           | Host application                 |
| Operating system        | Ubuntu 24.04      | EC2 server OS                    |

# **2. Understand the complete AWS architecture**

First, understand how a user request travels from the browser to the Flask application.

**User browser**

[http://EC2-PUBLIC-IP](http://EC2-PUBLIC-IP?utm_source=chatgpt.com)

**AWS Security Group**

Allows HTTP 80 and HTTPS 443

**EC2 – Ubuntu 24.04**

**Nginx – Port 80**

Receives browser requests and forwards them

127.0.0.1:8000

**Docker container**

**Gunicorn – Port 8000**

Application server

**Flask application**

Routes, authentication, product catalogue, cart and checkout

**SQLite database**

Users, products and orders

### **What happens when a user opens the website?**

Suppose a user enters:

`http://YOUR_EC2_PUBLIC_IP`

1. Browser sends an HTTP request to AWS EC2 on port 80.
2. AWS Security Group checks whether inbound traffic is allowed.
3. Nginx receives the request.
4. Nginx forwards the request to `127.0.0.1:8000`.
5. Docker forwards that traffic to Gunicorn inside the container.
6. Gunicorn passes the request to Flask.
7. Flask processes the requested URL.
8. Flask retrieves the required data from SQLite.
9. Flask returns HTML to Gunicorn.
10. Nginx sends the response back to the browser.

This is the complete request-response flow.

# **3. Understand the project directory structure**

Our project contains the following structure:

```plaintext
flaskkart/
│
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── product.html
│   └── cart.html
│
├── static/
│   └── style.css
│
└── README.md
```

Let's understand each file.

| File                 | Responsibility                               |
| -------------------- | -------------------------------------------- |
| `app.py`             | Main Python application logic                |
| `requirements.txt`   | Python dependencies                          |
| `Dockerfile`         | Instructions to build Docker image           |
| `docker-compose.yml` | Defines container configuration              |
| `.dockerignore`      | Excludes unnecessary files from Docker build |
| `.env.example`       | Example environment variables                |
| `templates/`         | HTML pages                                   |
| `static/`            | CSS and frontend assets                      |
| `README.md`          | Project documentation                        |

# **4. Python Flask application – app.py**

This is the most important file because it contains the application's business logic.

Flask is a lightweight Python web framework.

For example:

When a user visits:

`http://YOUR_EC2_PUBLIC_IP/`

Flask identifies the `/` route and returns the homepage.

A simplified Flask example:

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to FlaskKart"

if __name__ == "__main__":
    app.run()
```

Explanation:

- `Flask(__name__)` creates the Flask application.
- `@app.route("/")` defines the homepage URL.
- `home()` executes when the user visits the homepage.
- `return` sends the response to the browser.

Our actual project has more functionality, including authentication, products, cart and checkout.

### **Important application routes**

| Route           | Function                 |
| --------------- | ------------------------ |
| `/`             | Homepage and products    |
| `/register`     | Register new user        |
| `/login`        | User login               |
| `/logout`       | Logout                   |
| `/product/<id>` | Product details          |
| `/cart`         | Shopping cart            |
| `/checkout`     | Demo checkout            |
| `/health`       | Application health check |

**Production example:** If the homepage stops working, we can first check the Flask application logs and test the `/health` endpoint before investigating Nginx or AWS networking.

# **5. requirements.txt – Python dependencies**

This file contains all Python libraries required by our application.

```plaintext
Flask==3.1.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
gunicorn==23.0.0
psycopg[binary]==3.2.3
```

Why do we need these packages?

| Package          | Explanation                                           |
| ---------------- | ----------------------------------------------------- |
| Flask            | Creates the web application                           |
| Flask-SQLAlchemy | Connects Flask with databases                         |
| Flask-Login      | Handles user authentication sessions                  |
| Gunicorn         | Runs Flask using production WSGI workers              |
| psycopg          | PostgreSQL database driver for a future RDS migration |

To install dependencies locally:

```bash
pip install -r requirements.txt
```

To check installed packages:

```bash
pip list
```

# **6. Dockerfile – Build the application image**

Docker packages our application and its dependencies into an image.

Here is the Dockerfile structure used by the project:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/data

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000",
     "--workers", "2", "app:app"]
```

Let's understand every instruction.

**1. FROM**

```dockerfile
FROM python:3.12-slim
```

Uses the Python 3.12 slim image as the base image.

**2. WORKDIR**

```dockerfile
WORKDIR /app
```

Creates and sets `/app` as the working directory inside the container.

**3. COPY requirements.txt**

```dockerfile
COPY requirements.txt .
```

Copies the dependencies file into the container.

**4. RUN pip install**

```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

Installs the Python dependencies.

**5. COPY . .**

```dockerfile
COPY . .
```

Copies the application source code into the image.

**6. EXPOSE**

```dockerfile
EXPOSE 8000
```

Documents that the application listens on port 8000 inside the container. It does not publish that port to the host by itself.

**7. CMD**

```dockerfile
CMD ["gunicorn", "--bind", "0.0.0.0:8000",
     "--workers", "2", "app:app"]
```

Starts Gunicorn with two worker processes.

Important:

- `0.0.0.0` allows Gunicorn to listen on the container's network interfaces.
- `8000` is the application port.
- `app:app` means Python file `app.py`, Flask object `app`.

# **7. Docker Compose – Understand port mapping**

This was the important configuration we corrected during deployment.

Our Compose file uses:

```yaml
services:
  web:
    build: .
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      SECRET_KEY: ${SECRET_KEY:-local-demo-change-me}
      DATABASE_URL: sqlite:////app/data/flaskkart.db
    volumes:
      - flaskkart_data:/app/data

volumes:
  flaskkart_data:
```

Let's understand the port mapping:

```yaml
ports:
  - "127.0.0.1:8000:8000"
```

The format is:

`HOST_IP:HOST_PORT:CONTAINER_PORT`

| Value         | Meaning                                  |
| ------------- | ---------------------------------------- |
| `127.0.0.1`   | Only the EC2 server's loopback interface |
| First `8000`  | Port on the EC2 host                     |
| Second `8000` | Port inside the Docker container         |

Our final configuration

The application is accessible from the EC2 host through:

```bash
curl http://127.0.0.1:8000/health
```

But external users cannot directly access port 8000.

They must access Nginx on port 80 or 443.

**Why is this important?**

We don't want users to bypass Nginx and access Gunicorn directly. Nginx acts as the public-facing reverse proxy.

### **Understand Docker volume**

```yaml
volumes:
  - flaskkart_data:/app/data
```

This stores database files outside the container's writable filesystem.

If we recreate the container, the database data remains in the named volume.

Important:

- `docker compose down` preserves named volumes.
- `docker compose down -v` deletes the Compose-managed named volumes too.

# **8. Deploy the application on AWS EC2**

Now let's understand the deployment steps.

### **Step 1 – Launch EC2**

Recommended learning environment:

| Configuration | Value               |
| ------------- | ------------------- |
| AMI           | Ubuntu Server 24.04 |
| Instance type | t3.small            |
| Storage       | 20 GB gp3           |
| Key pair      | Your SSH key        |
| Network       | Public subnet       |
| Public IP     | Enabled             |

### **Step 2 – Configure Security Group**

Inbound rules:

| Type  | Port | Source       |
| ----- | ---- | ------------ |
| SSH   | 22   | Your IP only |
| HTTP  | 80   | 0.0.0.0/0    |
| HTTPS | 443  | 0.0.0.0/0    |

Do not expose ports 5000 or 8000 publicly.

### **Step 3 – Connect to EC2**

```bash
ssh -i my-key.pem ubuntu@EC2_PUBLIC_IP
```

Update Ubuntu:

```bash
sudo apt update
sudo apt upgrade -y
```

### **Step 4 – Install Docker**

Install Docker Engine and the Docker Compose plugin using Docker's official Ubuntu installation instructions.

Verify:

```bash
docker --version
docker compose version
```

Allow the `ubuntu` user to execute Docker commands if needed:

```bash
sudo usermod -aG docker ubuntu
```

Log out and log back in for the group membership to take effect.

### **Step 5 – Upload project**

From your local machine:

```bash
scp -i my-key.pem -r flaskkart ubuntu@EC2_PUBLIC_IP:/home/ubuntu/
```

Connect to EC2:

```bash
cd /home/ubuntu/flaskkart
```

### **Step 6 – Build and start Docker container**

```bash
sudo docker compose up --build -d
```

Check running containers:

```bash
sudo docker ps
```

Check application logs:

```bash
sudo docker compose logs -f web
```

Test the Flask application:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

# **9. Nginx – Reverse proxy configuration**

Nginx is the web server that receives public traffic and forwards it to Gunicorn.

Install Nginx:

```bash
sudo apt install nginx -y
```

Create configuration:

```bash
sudo nano /etc/nginx/sites-available/flaskkart
```

Add:

```nginx
server {
    listen 80;

    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8000;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/flaskkart \
/etc/nginx/sites-enabled/flaskkart
```

Disable the default Nginx site:

```bash
sudo rm /etc/nginx/sites-enabled/default
```

Test configuration:

```bash
sudo nginx -t
```

Reload Nginx:

```bash
sudo systemctl reload nginx
```

Now access:

```plaintext
http://EC2_PUBLIC_IP
```

# **10. Understand the Nginx welcome page issue we fixed**

Initially, when you opened the EC2 public IP, you saw the Nginx welcome page instead of FlaskKart.

Why did this happen?

Ubuntu's default Nginx configuration was still enabled.

Nginx was serving its default website rather than forwarding requests to FlaskKart.

We fixed it by disabling the default configuration:

```bash
sudo rm /etc/nginx/sites-enabled/default
```

And ensuring our FlaskKart configuration was enabled:

```bash
sudo ln -s /etc/nginx/sites-available/flaskkart \
/etc/nginx/sites-enabled/flaskkart
```

Then:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

This is a useful real-world troubleshooting scenario: when the server is reachable but the wrong website appears, check which Nginx virtual host is handling the request.

# **11. Real-time troubleshooting commands**

These commands are especially useful when the application stops working.

| Problem                   | Command                                 |
| ------------------------- | --------------------------------------- |
| Container stopped         | `sudo docker ps -a`                     |
| Container logs            | `sudo docker compose logs -f web`       |
| Restart application       | `sudo docker compose restart web`       |
| Rebuild image             | `sudo docker compose up --build -d`     |
| Check port 8000           | `sudo ss -lntp`                         |
| Test Flask                | `curl http://127.0.0.1:8000/health`     |
| Check Nginx status        | `sudo systemctl status nginx`           |
| Check Nginx logs          | `sudo tail -f /var/log/nginx/error.log` |
| Validate Nginx            | `sudo nginx -t`                         |
| Check Nginx configuration | `sudo nginx -T`                         |
| Check disk usage          | `df -h`                                 |
| Check memory              | `free -h`                               |

### **Example production troubleshooting scenario**

**Issue:** Website is not opening.

Follow this sequence:

1. Check whether EC2 is running.
2. Check Security Group inbound rules.
3. Check whether Nginx is running.
4. Check whether Docker container is running.
5. Check whether Gunicorn is listening on port 8000.
6. Test Flask directly using `curl`.
7. Check Nginx error logs.
8. Check Flask application logs.

This helps isolate whether the issue is at the AWS network, Nginx, Docker, Gunicorn or Flask layer.

# **12. Current architecture versus future production architecture**

Our current application is a learning MVP. It uses a single EC2 instance, Docker Compose, Nginx and SQLite.

For a more production-oriented architecture, we can evolve it as follows:

[AWS Architecture Diagrams and Use Cases | Creately](https://images.openai.com/static-rsc-4/v0pi4JW6kbz-b45pURiYa3g-v7OLUev9Pux2_sweiVQZ-0B86VUCBKbkwDl791ATg1cqfJf35tnVKMaB1FKGwmOGRvEJ_9X7d4AEkzoJ2bkljVPQQdWWRdswbh3361STmh5YviKi2cYmqbcBnmz5VYti-bB-XaF-YGaaOVkeej4?purpose=inline)

[creately.com](https://creately.com/blog/diagrams/aws-templates-for-architecture-diagrams/?utm_source=chatgpt.com)

| AWS service               | Purpose                     |
| ------------------------- | --------------------------- |
| Application Load Balancer | Distribute incoming traffic |
| EC2 Auto Scaling          | Scale application instances |
| ECR                       | Store Docker images         |
| RDS PostgreSQL            | Managed relational database |
| S3                        | Store product images        |
| Route 53                  | DNS management              |
| ACM                       | SSL/TLS certificates        |
| Secrets Manager           | Secure application secrets  |
| CloudWatch                | Logs and monitoring         |
| IAM                       | Access control              |

For an actual commercial e-commerce system, we would also need CSRF protection, stronger session and password security, admin authorization, database migrations, payment gateway integration, order management, backups, rate limiting and other controls. The current checkout is only a demonstration, not a real payment system.

# **13. Future DevOps implementation**

After understanding the application and AWS deployment, the next logical step is to automate the deployment using Jenkins.

**Developer pushes code**

Bitbucket repository

**Jenkins pipeline**

Checkout → Maven/Python tests → SonarQube

**Docker build and image push**

Amazon ECR

**Deployment**

EC2 initially, then Kubernetes/EKS

**Monitoring**

CloudWatch and application health checks

This will let you practise the complete DevOps lifecycle using one application, from source-code commit through deployment and monitoring.

**My recommendation:** Keep the current EC2 deployment as your baseline. Once you are comfortable with every component, move to Jenkins + ECR + EC2 automated deployment, then Terraform-managed AWS infrastructure, and finally EKS. This builds a practical project rather than jumping directly into a complicated architecture.
