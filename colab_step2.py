# @title 2. 上传模组 (Upload Mod)
# @markdown 运行此代码块后，点击下方的 "Choose Files" 按钮，上传您编译好的 `mod_fabric.jar` 文件。
# @markdown Run this block, then click "Choose Files" to upload your compiled `mod_fabric.jar`.

from google.colab import files
import shutil
import os

uploaded = files.upload()

for filename in uploaded.keys():
    print(f"User uploaded file: {filename}")
    # 移动文件到 mods 目录
    destination = os.path.join("/content/minecraft_server/mods", filename)
    shutil.move(filename, destination)
    print(f"Moved {filename} to {destination}")

print("Mod upload complete!")
