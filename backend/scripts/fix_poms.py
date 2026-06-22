import os
import re

backend_path = "backend"
services = os.listdir(backend_path)

def fix_pom(svc):
    pom_path = os.path.join(backend_path, svc, "pom.xml")
    if os.path.exists(pom_path):
        with open(pom_path, "r") as f: content = f.read()
        
        # Remove the problematic redis dependency from dependencyManagement
        content = re.sub(r'<dependency>\s*<groupId>org\.springframework\.boot</groupId>\s*<artifactId>spring-boot-starter-data-redis</artifactId>\s*</dependency>', '', content, flags=re.DOTALL)
        
        with open(pom_path, "w") as f: f.write(content)

for svc in services:
    if os.path.isdir(os.path.join(backend_path, svc)):
        fix_pom(svc)

print("Pom files fixed.")
