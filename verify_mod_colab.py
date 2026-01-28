# @title 一键验证奥特曼模组 (One-Click Verification)
# @markdown 运行此脚本将自动安装环境、请求上传模组文件，并启动服务器进行验证。
# @markdown Run this script to install dependencies, upload your mod, and verify it on a server.

import os
import urllib.request
import subprocess
import shutil
import time
import sys
from google.colab import files

def run_verification():
    print("=== 1. 安装环境 (Installing Environment) ===")
    subprocess.run(["apt-get", "update"], check=True)
    subprocess.run(["apt-get", "install", "-y", "openjdk-21-jre-headless"], check=True)

    # 创建服务器目录
    server_dir = "/content/minecraft_server"
    if os.path.exists(server_dir):
        shutil.rmtree(server_dir)
    os.makedirs(server_dir, exist_ok=True)
    os.chdir(server_dir)

    # 接受 EULA
    with open("eula.txt", "w") as f:
        f.write("eula=true\n")

    # 配置 server.properties
    with open("server.properties", "w") as f:
        f.write("online-mode=false\n")
        f.write("difficulty=peaceful\n") # 快速启动

    print("Downloading Fabric Installer...")
    fabric_installer_url = "https://maven.fabricmc.net/net/fabricmc/fabric-installer/1.0.1/fabric-installer-1.0.1.jar"
    urllib.request.urlretrieve(fabric_installer_url, "fabric-installer.jar")

    print("Installing Fabric Server (MC 1.21.1)...")
    # 注意：这里安装 1.21.1 环境用于测试，虽然模组代码兼容 1.21.8 API，但在 1.21.1 Fabric Loader 下
    # 如果不做复杂的版本元数据检查，通常能尝试加载。如果失败，说明 API 差异过大。
    # 鉴于用户最初请求 1.21.1，我们尝试用该环境加载。
    subprocess.run(["java", "-jar", "fabric-installer.jar", "server", "-mcversion", "1.21.1", "-downloadMinecraft"], check=True)

    mods_dir = os.path.join(server_dir, "mods")
    os.makedirs(mods_dir, exist_ok=True)

    print("\n=== 2. 上传模组 (Upload Mod) ===")
    print("请点击下方的 'Choose Files' 按钮上传您的 mod_fabric.jar 文件。")
    print("Please upload your mod_fabric.jar file now.")

    uploaded = files.upload()

    if not uploaded:
        print("未上传文件，终止验证。")
        return

    for filename in uploaded.keys():
        print(f"User uploaded: {filename}")
        destination = os.path.join(mods_dir, filename)
        shutil.move(filename, destination)
        print(f"Mod saved to: {destination}")

    print("\n=== 3. 启动服务器验证 (Verifying...) ===")
    print("正在启动服务器，请稍候... (这可能需要几分钟)")

    process = subprocess.Popen(
        ["java", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True
    )

    start_time = time.time()
    timeout = 300 # 5 minutes
    mod_loaded = False
    server_started = False

    try:
        while True:
            if time.time() - start_time > timeout:
                print("TIMEOUT: Server start timed out.")
                break

            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break

            if line:
                print(line.strip()) # 实时打印日志

                # 关键日志检查
                if "Loading mod 'armorstand'" in line:
                    mod_loaded = True
                    print(">>> [CHECK] ArmorStand Mod Detected! <<<")

                if "Registered entity armorstand:ultraman" in line or "ultraman" in line:
                     # 可能会有注册实体的日志，视 Fabric 配置而定
                     pass

                if "Done" in line and "For help" in line:
                    server_started = True
                    print(">>> [SUCCESS] Server Started Successfully! <<<")
                    process.terminate()
                    break
    except KeyboardInterrupt:
        print("Verification stopped by user.")
    finally:
        if process.poll() is None:
            process.kill()

    print("\n=== 验证结果 (Verification Result) ===")
    if mod_loaded:
        print("✅ 模组加载成功 (Mod Loaded)")
    else:
        print("❌ 模组未检测到加载 (Mod NOT Loaded)")

    if server_started:
        print("✅ 服务器启动成功 (Server Started)")
    else:
        print("❌ 服务器启动失败或超时 (Server Failed)")

if __name__ == "__main__":
    run_verification()
