import urllib.request
import zipfile
import io
import os

services = [
    {"name": "eureka-server", "deps": "cloud-eureka-server"},
    {"name": "api-gateway", "deps": "cloud-gateway,cloud-eureka"},
    {"name": "auth-service", "deps": "web,data-jpa,postgresql,cloud-eureka"},
    {"name": "trip-service", "deps": "web,data-jpa,postgresql,cloud-eureka"},
    {"name": "hotel-service", "deps": "web,data-jpa,postgresql,cloud-eureka"},
    {"name": "budget-service", "deps": "web,data-jpa,postgresql,cloud-eureka"},
    {"name": "split-service", "deps": "web,data-jpa,postgresql,cloud-eureka"}
]

for s in services:
    name = s["name"]
    deps = s["deps"]
    url = f"https://start.spring.io/starter.zip?type=maven-project&language=java&bootVersion=3.2.4&baseDir={name}&groupId=com.tripforge&artifactId={name}&name={name}&description={name}&packageName=com.tripforge.{name.replace('-', '')}&packaging=jar&javaVersion=17&dependencies={deps}"
    
    print(f"Downloading {name}...")
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.68.0'})
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                with zipfile.ZipFile(io.BytesIO(response.read())) as z:
                    z.extractall(".")
                print(f"Extracted {name}")
            else:
                print(f"Failed to download {name}: {response.status}")
    except Exception as e:
        print(f"Error downloading {name}: {e}")
