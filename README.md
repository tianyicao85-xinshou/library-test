# 图书管理系统（Python + Flask + MySQL）

一个简单的 Web 图书管理系统，包含：

- 图书管理：新增 / 删除 / 库存（馆藏数量、可借数量）
- 用户管理：管理员创建普通用户和管理员账号
- 借阅管理：登记借阅、登记归还，自动维护库存
- 登录权限：基于用户名密码登录，只有登录后才能访问系统

## 一、环境准备

- Python 3.9+（推荐 3.10）
- MySQL 8+
- Windows 下建议使用 PowerShell 终端

## 二、获取代码

假设代码已经在目录：

```text
C:\Users\87300
```

结构大致如下：

```text
app.py
config.py
models.py
requirements.txt
templates\
static\
```

## 三、MySQL 数据库初始化

1. 登录 MySQL：

```sql
CREATE DATABASE library_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER 'libuser'@'%' IDENTIFIED BY 'libpass123';
GRANT ALL PRIVILEGES ON library_db.* TO 'libuser'@'%';
FLUSH PRIVILEGES;
```

2. 在 `config.py` 中，使用环境变量或直接修改默认值，例如：

```python
DB_USER = os.environ.get("DB_USER", "libuser")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "libpass123")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "3306")
DB_NAME = os.environ.get("DB_NAME", "library_db")
```

推荐使用环境变量方式（更安全），见下一节。

## 四、本地运行（开发环境）

在 PowerShell 中执行：

```powershell
cd C:\Users\87300

python -m venv venv
.\venv\Scripts\activate

pip install -r requirements.txt

$env:DB_USER = "libuser"
$env:DB_PASSWORD = "libpass123"
$env:DB_HOST = "localhost"
$env:DB_PORT = "3306"
$env:DB_NAME = "library_db"
$env:SECRET_KEY = "change-this-in-production"

python .\app.py
```

启动后访问浏览器：

```text
http://127.0.0.1:5000
```

首次运行会自动建表，并创建默认管理员账号：

- 用户名：`admin`
- 密码：`admin123`

建议登录后立刻在“用户管理”里新增自己的管理员账号并修改默认密码。

## 五、主要功能说明

- 首页仪表盘：展示图书总数、用户总数、借阅中的数量
- 图书管理：
  - 新增图书（书名、作者、ISBN、馆藏数量）
  - 删除图书（若存在未归还记录则禁止删除）
- 用户管理（只有管理员可访问）：
  - 新增普通用户 / 管理员
- 借阅管理：
  - 选择用户 + 图书进行借阅登记
  - 归还登记后自动恢复库存

## 六、简单部署思路（生产环境示例）

推荐在 Linux 服务器上部署，方式之一：

1. 安装依赖：

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip mysql-server -y
```

2. 配置 MySQL（建库、建用户与上述一致），并保证应用服务器可以访问数据库。

3. 部署代码：

```bash
cd /opt
sudo mkdir library_app && sudo chown $USER:$USER library_app
cd library_app
# 将当前项目代码上传到此目录

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

4. 设置环境变量（可写在 `env.sh` 或 systemd 服务文件里）：

```bash
export DB_USER="libuser"
export DB_PASSWORD="libpass123"
export DB_HOST="127.0.0.1"
export DB_PORT="3306"
export DB_NAME="library_db"
export SECRET_KEY="a-strong-secret-key"
```

5. 初始化数据库表（在应用目录下 Python 交互式执行一次或运行 `app.py` 一次），确保表和管理员账号已创建。

6. 使用 gunicorn 启动（示例）：

```bash
source venv/bin/activate
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"
```

7. 再配合 Nginx 做反向代理和 HTTPS（可按常规 Flask + gunicorn + Nginx 部署教程配置）。

---

如你有更具体的部署环境（例如：必须在 Windows 服务器、Docker 部署等），可以告诉我，我可以继续帮你写对应的部署脚本（如 `docker-compose.yml`、Nginx 配置等）。
