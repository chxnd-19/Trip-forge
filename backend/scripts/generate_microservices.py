import os

microservices = [
    "auth-service",
    "trip-service",
    "hotel-service",
    "budget-service",
    "split-service"
]

base_pom = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.2.4</version>
        <relativePath/> <!-- lookup parent from repository -->
    </parent>
    <groupId>com.tripforge</groupId>
    <artifactId>{name}</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <name>{name}</name>
    <description>{name}</description>
    <properties>
        <java.version>17</java.version>
        <spring-cloud.version>2023.0.1</spring-cloud.version>
    </properties>
    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-data-jpa</artifactId>
        </dependency>
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <scope>runtime</scope>
        </dependency>
        <dependency>
            <groupId>org.springframework.cloud</groupId>
            <artifactId>spring-cloud-starter-netflix-eureka-client</artifactId>
        </dependency>
    </dependencies>
    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.cloud</groupId>
                <artifactId>spring-cloud-dependencies</artifactId>
                <version>${spring-cloud.version}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>
    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
"""

main_class_template = """package com.tripforge.{pkg};

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.client.discovery.EnableDiscoveryClient;

@SpringBootApplication
@EnableDiscoveryClient
public class {class_name} {
    public static void main(String[] args) {
        SpringApplication.run({class_name}.class, args);
    }
}
"""

application_yml_template = """server:
  port: {port}

spring:
  application:
    name: {name}
  datasource:
    url: ${SPRING_DATASOURCE_URL:jdbc:postgresql://db:5432/tripforge_db}
    username: ${SPRING_DATASOURCE_USERNAME:tripforge}
    password: ${SPRING_DATASOURCE_PASSWORD:password}
  jpa:
    hibernate:
      ddl-auto: update

eureka:
  client:
    serviceUrl:
      defaultZone: ${EUREKA_CLIENT_SERVICEURL_DEFAULTZONE:http://localhost:8761/eureka/}
"""

port_mapping = {
    "auth-service": 8081,
    "trip-service": 8082,
    "hotel-service": 8083,
    "budget-service": 8084,
    "split-service": 8085
}

for name in microservices:
    pkg = name.replace('-', '')
    class_name = "".join([word.capitalize() for word in name.split("-")]) + "Application"
    
    # Base package
    base_dir = f"{name}/src/main/java/com/tripforge/{pkg}"
    os.makedirs(base_dir, exist_ok=True)
    os.makedirs(f"{name}/src/main/resources", exist_ok=True)
    
    # MVC layers
    os.makedirs(f"{base_dir}/controller", exist_ok=True)
    os.makedirs(f"{base_dir}/service", exist_ok=True)
    os.makedirs(f"{base_dir}/repository", exist_ok=True)
    os.makedirs(f"{base_dir}/model", exist_ok=True)
    
    with open(f"{name}/pom.xml", "w") as f:
        f.write(base_pom.replace("{name}", name))
        
    with open(f"{base_dir}/{class_name}.java", "w") as f:
        f.write(main_class_template.replace("{pkg}", pkg).replace("{class_name}", class_name))
        
    with open(f"{name}/src/main/resources/application.yml", "w") as f:
        f.write(application_yml_template.replace("{name}", name).replace("{port}", str(port_mapping[name])))

print("Business Microservices generated with proper MVC layers.")
