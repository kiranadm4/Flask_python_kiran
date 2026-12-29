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
