# @title 一键验证奥特曼模组 (One-Click Verification)
# @markdown **运行前请先上传文件！**
# @markdown 请先将您编译好的 `mod_fabric.jar` 文件直接拖入左侧的文件栏（当前目录）中，然后运行此脚本。
# @markdown **Upload file first!** Drag and drop your `mod_fabric.jar` into the files sidebar (current directory) before running this.

import os
import urllib.request
import subprocess
import shutil
import time
import sys
import glob

def run_verification():
    print("=== 1. 安装环境 (Installing Environment) ===")
    subprocess.run(["apt-get", "update"], check=True)
    subprocess.run(["apt-get", "install", "-y", "openjdk-21-jre-headless"], check=True)

    # 创建服务器目录
    server_dir = "/content/minecraft_server"
    if os.path.exists(server_dir):
        shutil.rmtree(server_dir)
    os.makedirs(server_dir, exist_ok=True)

    # 查找当前目录下的 jar 包
    print("\n=== 2. 查找模组文件 (Finding Mod File) ===")
    current_dir = os.getcwd()
    jar_files = glob.glob(os.path.join(current_dir, "*.jar"))

    # 过滤掉非模组文件 (如 installer)
    mod_file = None
    for f in jar_files:
        if "fabric-installer" not in f and "server-launch" not in f:
            mod_file = f
            break

    if not mod_file:
        print("❌ 错误：未在当前目录下找到模组 jar 文件！")
        print("请确保您已经将 'mod_fabric.jar' 上传到了 Colab 的文件区域。")
        return

    print(f"✅ 找到模组文件: {mod_file}")

    os.chdir(server_dir)

    # 接受 EULA
    with open("eula.txt", "w") as f:
        f.write("eula=true\n")

    # 配置 server.properties
    with open("server.properties", "w") as f:
        f.write("online-mode=false\n")
        f.write("difficulty=peaceful\n")

    print("Downloading Fabric Installer...")
    fabric_installer_url = "https://maven.fabricmc.net/net/fabricmc/fabric-installer/1.0.1/fabric-installer-1.0.1.jar"
    urllib.request.urlretrieve(fabric_installer_url, "fabric-installer.jar")

    print("Installing Fabric Server (MC 1.21.1)...")
    subprocess.run(["java", "-jar", "fabric-installer.jar", "server", "-mcversion", "1.21.1", "-downloadMinecraft"], check=True)

    mods_dir = os.path.join(server_dir, "mods")
    os.makedirs(mods_dir, exist_ok=True)

    # 复制模组
    shutil.copy(mod_file, mods_dir)
    print(f"模组已复制到: {mods_dir}")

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
                print(line.strip())

                if "Loading mod 'armorstand'" in line:
                    mod_loaded = True
                    print(">>> [CHECK] ArmorStand Mod Detected! <<<")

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
