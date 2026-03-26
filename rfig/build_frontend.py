import os
import shutil
import subprocess

src_dir = r"c:\Users\lenovo\Desktop\#JOURNEY\Hackathons\IDEA 2.0 hackathon\IDEA2.0\rfig\frontend_cra"
dest_dir = r"C:\Users\lenovo\AppData\Local\Temp\rfig-cra-clean"

if os.path.exists(dest_dir):
    shutil.rmtree(dest_dir, ignore_errors=True)
os.makedirs(dest_dir, exist_ok=True)

for item in ["src", "public", "package.json", "tailwind.config.js", "postcss.config.js"]:
    s = os.path.join(src_dir, item)
    d = os.path.join(dest_dir, item)
    if os.path.exists(s):
        if os.path.isdir(s):
            shutil.copytree(s, d)
        else:
            shutil.copy2(s, d)

print("Isolated CRA files copied.")
subprocess.run("npm install", cwd=dest_dir, shell=True, check=True)
print("Npm install complete.")

# We temporarily rename the homepage or paths if needed. Not needed.
subprocess.run("npm run build", cwd=dest_dir, shell=True, check=True)
print("React build complete.")

dist_dest = os.path.join(src_dir, "build")
if os.path.exists(dist_dest):
    shutil.rmtree(dist_dest, ignore_errors=True)

built_src = os.path.join(dest_dir, "build")
if os.path.exists(built_src):
    shutil.copytree(built_src, dist_dest)
    print("Copied dist backward flawlessly.")
else:
    print("Build artifact not found in temp dir!")
