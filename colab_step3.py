# @title 3. 启动服务器验证 (Run Server Verification)
# @markdown 运行此代码块启动服务器。我们将监控日志以确认模组加载和实体注册。
# @markdown Run this block to start the server. We will monitor logs for mod loading and entity registration.

import subprocess
import time
import sys

os.chdir("/content/minecraft_server")

# 配置 server.properties 以允许非正版连接 (可选，方便测试)
with open("server.properties", "a") as f:
    f.write("online-mode=false\n")

print("Starting Minecraft Server...")
process = subprocess.Popen(
    ["java", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1,
    universal_newlines=True
)

start_time = time.time()
timeout = 300 # 5分钟超时

try:
    while True:
        if time.time() - start_time > timeout:
            print("TIMEOUT: Server took too long to start.")
            break

        line = process.stdout.readline()
        if not line and process.poll() is not None:
            break

        if line:
            print(line.strip())

            # 检查模组是否加载
            if "Loading mod 'armorstand'" in line:
                print(">>> VERIFICATION SUCCESS: ArmorStand Mod Loaded! <<<")

            # 检查服务器是否完成启动
            if "Done" in line and "For help" in line:
                print(">>> VERIFICATION SUCCESS: Server Started Successfully! <<<")
                process.terminate()
                break

except KeyboardInterrupt:
    print("Interrupted by user.")
finally:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except:
            process.kill()
