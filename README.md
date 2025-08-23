# inventory-apps-flask-node

Este repositorio contiene **dos implementaciones** de una aplicación de inventario (para fines educativos en la Universidad del Norte):
- **Flask (Python)** con plantillas HTML.
- **Node.js (Express + EJS)**.

Ambas pueden conectarse a **MySQL** (RDS o local) usando variables de entorno.

---

## 📦 Estructura sugerida

```
inventory-apps-flask-node/
├─ flask-inventory/          # App Flask
├─ node-inventory/           # App Node.js
├─ docker/
│  ├─ python/Dockerfile      # Dockerfile centralizado (Python)
│  └─ node/Dockerfile        # Dockerfile centralizado (Node)
└─ images/
   ├─ EC2/                   # Capturas de EC2
   └─ RDS/                   # Capturas de RDS
```

> Si tu estructura difiere, ajusta rutas de `docker build -f ...` y de las imágenes de este README.

---

## ✅ Prerrequisitos

- **Python 3.11+** y **pip**
- **Node.js 18+** y **npm**
- **MySQL** (Amazon RDS o local)
- (Opcional) **Docker** Desktop

---

## 🔐 Variables de entorno (ambas apps)

Crea un archivo `.env` **en cada proyecto** (`flask-inventory/.env` y `node-inventory/.env`):

```dotenv
# MySQL (RDS o local)
DB_HOST=database-1.xxxxxx.us-east-1.rds.amazonaws.com   # o 127.0.0.1 si es local/túnel SSM
DB_PORT=3306
DB_NAME=inventoryApp
DB_USER=admin
DB_PASSWORD=<tu-password>
DB_SSL=true    # false si usas MySQL local sin SSL

# Puertos de las apps
# Flask
PORT=5000
# Node (ponlo en el .env de Node)
# PORT=3000
```

> No subas `.env` al repo; añádelo a `.gitignore`.

---

## 🐍 Ejecutar **Flask** en local

```bash
cd flask-inventory
python -m venv .venv

# Activar venv:
# Linux/Mac:
source .venv/bin/activate
# Windows PowerShell:
# .\.venv\Scripts\Activate.ps1
# Windows CMD:
# .\.venv\Scripts\activate

pip install -r requirements.txt
# Si existe .env.example:
# cp .env.example .env  # y edita valores
python app.py
```

- App: http://localhost:5000

---

## 🟩 Ejecutar **Node.js** en local

```bash
cd node-inventory
# Si existe .env.example:
# cp .env.example .env  # y edita valores
npm install
npm start
```

- App: http://localhost:3000

---

## 🐳 Construir y correr con **Docker**

> Comandos tal y como se usan en este repo. Se crea el archivo .env dentro de cada implementación.

### Flask (Python)

```cmd
docker build -f docker/python/Dockerfile -t python-test .
docker run -p 5000:5000 python-test
```

### Node

```cmd
docker build -f docker/node/Dockerfile -t node-test .
docker run -p 3000:3000 node-test
```

---

## 🧪 Pruebas rápidas de conectividad MySQL

- **Cliente MySQL**:
  ```bash
  mysql -h $DB_HOST -u $DB_USER -p -P 3306 --ssl-mode=REQUIRED -e "SELECT 1;"
  ```

- **Windows PowerShell** (probar puerto):
  ```powershell
  Test-NetConnection <tu-endpoint-rds> -Port 3306
  ```
  Si `TcpTestSucceeded` = `False`, hay un bloqueo de red (SG/NACL/VPC/ISP).

- **Plan B en redes restringidas (túnel SSM)**:
  ```powershell
  aws ssm start-session `
    --target i-XXXXXXXXXXXX `
    --document-name AWS-StartPortForwardingSessionToRemoteHost `
    --parameters '{"host":["<tu-endpoint-rds>"],"portNumber":["3306"],"localPortNumber":["13306"]}'
  ```
  Y en `.env`: `DB_HOST=127.0.0.1` y `DB_PORT=13306`.

---

## 📸 Creando la base de datos en **Amazon RDS (MySQL)** — Capturas guiadas

A continuación se muestran los pasos para crear una instancia RDS MySQL para la app.  
> Nota: GitHub renderiza rutas con espacios si las envuelves en `< >`.

### 1) Elegir motor y versión
![RDS — Engine MySQL](<images/RDS/Captura de pantalla 2025-08-20 211933.png>)

**Qué hago aquí:**
- **Creation method:** *Standard create*  
- **Engine type:** **MySQL** (MySQL Community)  
- **Engine version:** **8.0.42** (o estable reciente)

---

### 2) Plantilla y disponibilidad
![RDS — Template y deployment](<images/RDS/Captura de pantalla 2025-08-20 212101.png>)

**Qué hago aquí:**
- **Templates:** *Free tier*  
- **Deployment options:** *Single-AZ DB instance* (para demo)  
  > En producción, considerar **Multi-AZ**.

---

### 3) Identificador, credenciales y clase
![RDS — Identificador, credenciales y clase](<images/RDS/Captura de pantalla 2025-08-20 212200.png>)

**Qué hago aquí:**
- **DB instance identifier:** `database-1`  
- **Master username:** `admin`  
- **Credentials management:** *Self managed* + **Auto generate password** (guardar al final)  
- **DB instance class:** **db.t4g.micro** (free tier)

---

### 4) Almacenamiento
![RDS — Storage](<images/RDS/Captura de pantalla 2025-08-20 212415.png>)
- **Storage type:** *General Purpose SSD (gp2/gp3)*  
- **Allocated storage:** **20 GiB**

---

### 5) Conectividad (VPC, subredes y acceso)
![RDS — Connectivity](<images/RDS/Captura de pantalla 2025-08-20 212446.png>)

**Qué hago aquí:**
- **VPC** y **DB subnet group** del proyecto  
- **Public access:** **Yes** (solo demo)  
- **VPC security group:** `default` (ajustar reglas después)  
- **Certificate authority:** `rds-ca-rsa2048-g1`

> 🔒 Recomendación: en proyectos reales, **Public access: No** y 3306 **solo** desde el **SG** de EC2/ECS o tu **IP/32**.

---

### 6) Autenticación, monitoreo y opciones extra
![RDS — Auth, monitoring y DB name](<images/RDS/Captura de pantalla 2025-08-20 212610.png>)

**Qué hago aquí:**
- **Authentication:** *Password authentication*  
- **Monitoring:** *Database Insights — Standard*  
- **Initial database name:** `inventoryApp`  
- **Parameter/Option groups:** por defecto  
- **Backups:** habilitados

> Espera estado **available**, copia el **endpoint** y la **contraseña** (botón *View credential details*).

---

## 🚀 Lanzando una **instancia EC2** — Capturas guiadas

### 1) Elegir AMI, tipo de instancia y par de llaves
![Launch an instance — AMI, tipo, key pair](<images/EC2/Captura de pantalla 2025-08-22 201736.png>)

**Qué hago aquí:**
- **Name:** `Test-Instance`  
- **AMI:** Ubuntu **24.04 LTS (x86_64)**  
- **Instance type:** **t3.micro** (free tier)  
- **Key pair:** crear/seleccionar (o usar **SSM** en vez de SSH)

### 2) Red/seguridad y almacenamiento
![Launch an instance — red/SG y almacenamiento](<images/EC2/Captura de pantalla 2025-08-22 202156.png>)

**Qué hago aquí:**
- **Network/Subnet:** VPC correcta  
- **Auto-assign public IP:** **Enable** (demo)  
- **Security Groups:** abrir **HTTP/80** y/o **HTTPS/443**; **No** abrir 3306 al mundo  
- **Storage:** **8 GiB gp3** (suficiente para demo)

> **Siguientes pasos**: conectar por **SSH** o **SSM**, instalar Docker (o usar *user data*), configurar variables de **RDS MySQL** y desplegar el contenedor.

---

## 🛡️ Buenas prácticas rápidas

- Limita el puerto **3306** a tu **IP/32** o al **Security Group** que consuma la DB.
- Mantén `DB_SSL=true` con RDS; valida CA si tu política lo exige.
- Gestiona secretos con **AWS Secrets Manager / SSM Parameter Store** y **GitHub Secrets**.
- Protege ramas (`main`/`release`) y usa PRs; habilita **Dependabot** y **CODEOWNERS**.

---

## ❓ Troubleshooting típico

- **Timeout al 3306 desde tu PC**: revisa SG/NACL/Subnets/Route a IGW; prueba `Test-NetConnection`. Si tu red bloquea 3306, usa **túnel SSM** (puerto local 13306).
- **Credenciales inválidas**: verifica usuario/clave y que `DB_NAME` exista.
- **SSL requerido**: si el parámetro `require_secure_transport` está activo, usa `DB_SSL=true`.

---
