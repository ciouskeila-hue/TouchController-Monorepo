# @title 1. 环境准备 & 依赖安装 (Setup Environment)
# @markdown 点击左侧的运行按钮。这将安装 OpenJDK 21 并下载 Fabric Loader。
# @markdown Click the run button. This installs OpenJDK 21 and downloads Fabric Loader.

!apt-get update
!apt-get install -y openjdk-21-jre-headless

import os
import urllib.request
import subprocess

# 创建服务器目录
server_dir = "/content/minecraft_server"
os.makedirs(server_dir, exist_ok=True)
os.chdir(server_dir)

# 接受 EULA
with open("eula.txt", "w") as f:
    f.write("eula=true\n")

# 下载 Fabric Server Launchar (Installer)
print("Downloading Fabric Installer...")
fabric_installer_url = "https://maven.fabricmc.net/net/fabricmc/fabric-installer/1.0.1/fabric-installer-1.0.1.jar"
urllib.request.urlretrieve(fabric_installer_url, "fabric-installer.jar")

# 安装 Fabric Server (对应 Minecraft 1.21.1)
print("Installing Fabric Server for Minecraft 1.21.1...")
subprocess.run(["java", "-jar", "fabric-installer.jar", "server", "-mcversion", "1.21.1", "-downloadMinecraft"], check=True)

# 创建 mods 目录
os.makedirs("mods", exist_ok=True)

print("Setup complete!")
