import os

services = {
    "auth-service": {
        "entity": "User",
        "entity_fields": "private Long id; private String username; private String password; private String email;",
        "controller_methods": """
    @PostMapping("/register")
    public String register() { return "Register logic here"; }
    
    @PostMapping("/login")
    public String login() { return "Login logic here"; }
"""
    },
    "trip-service": {
        "entity": "Trip",
        "entity_fields": "private Long id; private String destination; private String startDate; private String endDate; private Long userId;",
        "controller_methods": """
    @PostMapping("/")
    public String createTrip() { return "Create trip logic here"; }
    
    @GetMapping("/{userId}")
    public String getTrips() { return "Get trips logic here"; }
"""
    },
    "hotel-service": {
        "entity": "Hotel",
        "entity_fields": "private Long id; private String name; private Double price; private Double rating;",
        "controller_methods": """
    @GetMapping("/search")
    public String searchHotels() { return "Search hotels logic here (calls ML Service)"; }
"""
    },
    "budget-service": {
        "entity": "Budget",
        "entity_fields": "private Long id; private Long tripId; private Double totalAmount; private Double hotelCost; private Double flightsCost;",
        "controller_methods": """
    @PostMapping("/calculate")
    public String calculateBudget() { return "Calculate budget logic here"; }
"""
    },
    "split-service": {
        "entity": "SplitDetail",
        "entity_fields": "private Long id; private Long tripId; private Double totalAmount; private Double perPersonAmount; private Integer numTravelers;",
        "controller_methods": """
    @PostMapping("/calculate")
    public String calculateSplit() { return "Calculate split logic here"; }
"""
    }
}

for service_name, config in services.items():
    pkg_name = service_name.replace('-', '')
    base_dir = f"{service_name}/src/main/java/com/tripforge/{pkg_name}"
    entity_name = config["entity"]
    
    # 1. Entity
    entity_code = f"""package com.tripforge.{pkg_name}.model;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "{entity_name.lower()}s")
public class {entity_name} {{
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    {config['entity_fields']}

    // Getters and Setters omitted for brevity in MVP
}}
"""
    with open(f"{base_dir}/model/{entity_name}.java", "w") as f: f.write(entity_code)

    # 2. Repository
    repo_code = f"""package com.tripforge.{pkg_name}.repository;

import com.tripforge.{pkg_name}.model.{entity_name};
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface {entity_name}Repository extends JpaRepository<{entity_name}, Long> {{
}}
"""
    with open(f"{base_dir}/repository/{entity_name}Repository.java", "w") as f: f.write(repo_code)

    # 3. Service
    service_code = f"""package com.tripforge.{pkg_name}.service;

import com.tripforge.{pkg_name}.repository.{entity_name}Repository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class {entity_name}Service {{
    @Autowired
    private {entity_name}Repository repository;
    
    // Business logic goes here
}}
"""
    with open(f"{base_dir}/service/{entity_name}Service.java", "w") as f: f.write(service_code)

    # 4. Controller
    api_path = service_name.split("-")[0] + "s"
    if service_name == "auth-service": api_path = "auth"
    
    controller_code = f"""package com.tripforge.{pkg_name}.controller;

import com.tripforge.{pkg_name}.service.{entity_name}Service;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/{api_path}")
public class {entity_name}Controller {{
    @Autowired
    private {entity_name}Service service;

{config['controller_methods']}
}}
"""
    with open(f"{base_dir}/controller/{entity_name}Controller.java", "w") as f: f.write(controller_code)

print("Java boilerplate successfully generated.")
