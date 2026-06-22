import os
import re

backend_path = r"backend"
services = [d for d in os.listdir(backend_path) if os.path.isdir(os.path.join(backend_path, d))]

def fix_pom(svc):
    pom_path = os.path.join(backend_path, svc, "pom.xml")
    if os.path.exists(pom_path):
        with open(pom_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Remove dependencies without version in dependencyManagement
        # This regex looks for dependency blocks inside dependencyManagement that lack a version tag
        
        dm_match = re.search(r'<dependencyManagement>.*?</dependencyManagement>', content, re.DOTALL)
        if dm_match:
            dm_content = dm_match.group(0)
            # Find all dependencies in dm_content
            deps = re.findall(r'<dependency>.*?</dependency>', dm_content, re.DOTALL)
            fixed_dm_content = dm_content
            for dep in deps:
                if '<version>' not in dep and '<scope>import</scope>' not in dep:
                    print(f"Removing invalid dependency from {svc}: {dep.strip()}")
                    fixed_dm_content = fixed_dm_content.replace(dep, "")
            
            # Clean up empty lines/extra space
            fixed_dm_content = re.sub(r'\n\s*\n', '\n', fixed_dm_content)
            content = content.replace(dm_content, fixed_dm_content)
        
        with open(pom_path, "w", encoding="utf-8") as f:
            f.write(content)

for svc in services:
    fix_pom(svc)

print("All Pom files fixed.")
