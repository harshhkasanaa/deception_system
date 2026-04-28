# 🛡️ Dynamic Dockerized Deception System (DDDS)

## Overview

The **Dynamic Dockerized Deception System (DDDS)** is a container-based cyber deception platform designed to simulate realistic network services while capturing attacker activity for analysis. It dynamically deploys multiple honeypot services on randomized ports and rotates them periodically to reduce predictability and resist automated reconnaissance tools.

This system is built to support **cybersecurity research, enterprise defense visibility, training labs, and dataset generation** through structured packet capture and automated analysis workflows.

The architecture follows the principles described in the research work **"Adaptive Containerized Honeypots Using Docker for Enhanced Network Defense."**

---

# 🎯 Core Features

* 🔄 Dynamic randomized port deployment
* 🐳 Docker-based service isolation
* 🧩 Multi-service honeypot architecture
* 📡 Real-time packet capture using tcpdump
* 📊 PCAP traffic analysis and summary generation
* 🖥️ Interactive monitoring console interface
* 📁 Structured service-wise logging
* ⚡ Lightweight and scalable deployment
* 🧠 Dataset generation for security analytics
* 🔧 Fully customizable services and configurations

---

# 🧠 System Architecture

The DDDS system uses containerized service simulation combined with automated orchestration.

Each honeypot service runs inside an isolated Docker container with a parallel tcpdump process capturing inbound traffic.

## Deployed Services

| Service | Purpose                             |
| ------- | ----------------------------------- |
| SSH     | Credential brute-force simulation   |
| HTTP    | Web request probing simulation      |
| FTP     | File interaction simulation         |
| SMTP    | Mail interaction simulation         |
| Telnet  | Legacy login interaction simulation |

Each service is exposed on **randomized host ports**, making the attack surface unpredictable.

Captured traffic is stored as:

```
logs/<service>/*.pcap
```

These PCAP files are later analyzed to generate structured behavioral insights.

---

# 🔍 Use Cases

This system is designed to be practical across multiple cybersecurity domains.

## 1️⃣ Cybersecurity Research

* Attack behavior analysis
* Protocol interaction study
* Reconnaissance pattern detection
* Honeypot effectiveness research

## 2️⃣ Enterprise Network Defense

* Unauthorized access detection
* Threat visibility enhancement
* Early reconnaissance detection
* Deception layer integration

## 3️⃣ Security Training Labs

* Red Team / Blue Team exercises
* Ethical hacking simulations
* Network defense demonstrations
* Cyber range environments

## 4️⃣ Dataset Generation for Machine Learning

* Intrusion detection datasets
* Traffic classification datasets
* Behavioral analysis models
* Security analytics pipelines

---

# ⚙️ System Requirements

## Operating System

Recommended:

* Kali Linux
* Ubuntu Linux
* Debian-based Linux

Supported:

* Any Linux system with Docker support

---

## Software Dependencies

Required:

* Python 3.8+
* Docker Engine
* tcpdump

Optional but recommended:

* Nmap (traffic simulation)
* Hydra (brute-force simulation)
* Wireshark (packet inspection)

---

# 📦 Installation Guide

## Step 1 — Clone Repository

```
git clone https://github.com/harshhkasanaa/deception-system.git
cd deception-system
```

---

## Step 2 — Install Python Dependencies

```
pip install -r requirements.txt
```
# If system gets Stuck becuase of heavy dependencies, then Use:

```
sudo apt install -y \
python3-scapy \
python3-psutil \
python3-pandas \
python3-numpy \
python3-matplotlib

```

---

## Step 3 — Build Docker Images

Run the following commands from project root:

```
docker build -t deception_ssh docker/ssh/
docker build -t deception_http docker/http/
docker build -t deception_ftp docker/ftp/
docker build -t deception_telnet docker/telnet/
docker build -t deception_smtp docker/smtp/
```

---

# 🚀 Running the System

## Start Honeypot Services

```
cd scripts
bash launch_randomport.sh
```

This will:

* Launch multiple honeypot containers
* Assign randomized ports
* Start packet capture automatically
* Rotate services periodically

---

## Launch Monitoring Console

```
python deception_console.py
```

Console displays:

* System statistics
* Active containers
* PCAP statistics
* Result summaries
* Command execution logs

---

## Generate Traffic Analysis Results

```
python generate_results.py
```

Output files:

```
results_summary.csv
reports.txt
```

These contain structured packet analysis results.

---

# 📁 Project Structure

```
deception-system/
│
├── docker/
│   ├── ssh/
│   ├── http/
│   ├── ftp/
│   ├── smtp/
│   ├── telnet/
│
├── scripts/
│   ├── deception_console.py
│   ├── container_utils.py
│   ├── system_utils.py
│   ├── pcap_utils.py
│   ├── generate_results.py
│   ├── export_csv.py
│   ├── launch_randomport.sh
│
├── analyzer/
├── api/
│
├── test_wordlist.txt
├── requirements.txt
├── README.md
```

---

# 🔧 Service Customization (Important Feature)

One of the major strengths of this system is its **flexibility and customization capability**.

You can modify services based on your requirements.

## Customize Services

You can:

* Add new services
* Remove unused services
* Change service configurations
* Modify authentication behavior
* Simulate different environments

Examples:

### Customize FTP Service

Edit:

```
docker/ftp/vsftpd.conf
```

You can:

* Change anonymous access
* Modify passive port ranges
* Customize directory structure
* Simulate file systems

---

### Customize Telnet Service

Edit:

```
docker/telnet/telnetd.conf
```

You can:

* Adjust login behavior
* Customize login responses
* Simulate legacy environments

---

### Customize HTTP Service

Modify:

```
docker/http/
```

You can:

* Add fake web pages
* Simulate vulnerable endpoints
* Deploy custom HTML content

---

### Add New Services (Advanced)

You can add services like:

* MySQL
* Redis
* SMB
* RDP
* MQTT

Steps:

1. Create new Dockerfile
2. Configure service
3. Add tcpdump capture
4. Update launch script

This makes the system adaptable to **custom enterprise environments or research needs**.

---

# 📊 Logging and Data Collection

All traffic is captured automatically.

Logs stored as:

```
logs/
├── ssh/
├── http/
├── ftp/
├── smtp/
├── telnet/
```

Each contains:

```
*.pcap
```

Captured traffic includes:

* Connection attempts
* Authentication attempts
* Protocol interactions
* Scanner behavior

These datasets can be used for:

* Threat analysis
* Machine learning
* Intrusion detection
* Security analytics

---

# 🔐 Security Notice

This system is intended strictly for:

* Educational use
* Research use
* Defensive cybersecurity environments

Do **NOT** deploy:

* On production networks
* On public internet systems
* Without authorization

Misuse may violate cybersecurity laws.

---

# 📈 Future Improvements

Potential enhancements include:

* SIEM integration
* Real-time dashboards
* Machine learning attack detection
* Threat intelligence feeds
* Distributed honeypot networks
* Cloud-native deployments

---

# 📚 Research Basis

This project follows the architectural design principles from:

**Adaptive Containerized Honeypots Using Docker for Enhanced Network Defense**

The system demonstrates:

* Dynamic port rotation
* Containerized deception services
* Realistic traffic capture
* Lightweight resource usage
* Scalable deception infrastructure

---

# 👨‍💻 Author

**Harsh Kasana**

Cybersecurity Researcher
Backend & Security Developer

Specialization Areas:

* Cyber Deception Systems
* Network Security
* Container Security
* Traffic Analysis

---

# ⭐ License

MIT License

You are free to use, modify, and distribute this project under the MIT license.
