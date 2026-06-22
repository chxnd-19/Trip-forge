import os

# 1. Auth Service Refactor
auth_base = "auth-service/src/main/java/com/tripforge/authservice"
os.makedirs(f"{auth_base}/entity", exist_ok=True)
os.makedirs(f"{auth_base}/repository", exist_ok=True)

user_entity = """package com.tripforge.authservice.entity;

import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "users")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(unique = true, nullable = false)
    private String username;
    
    @Column(nullable = false)
    private String password;
    
    @Column(unique = true, nullable = false)
    private String email;
}
"""
with open(f"{auth_base}/entity/User.java", "w") as f: f.write(user_entity)

user_repo = """package com.tripforge.authservice.repository;

import com.tripforge.authservice.entity.User;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface UserRepository extends JpaRepository<User, Long> {
    Optional<User> findByUsername(String username);
}
"""
with open(f"{auth_base}/repository/UserRepository.java", "w") as f: f.write(user_repo)

# 2. Trip Service Refactor
trip_base = "trip-service/src/main/java/com/tripforge/tripservice"
os.makedirs(f"{trip_base}/entity", exist_ok=True)
os.makedirs(f"{trip_base}/repository", exist_ok=True)

trip_entity = """package com.tripforge.tripservice.entity;

import jakarta.persistence.*;
import lombok.*;
import java.util.List;

@Entity
@Table(name = "trips")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Trip {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String destination;
    private String startDate;
    private String endDate;
    private Double budget;
    private Integer numTravelers;
    
    @ElementCollection
    private List<String> interests;
}
"""
with open(f"{trip_base}/entity/Trip.java", "w") as f: f.write(trip_entity)

trip_repo = """package com.tripforge.tripservice.repository;

import com.tripforge.tripservice.entity.Trip;
import org.springframework.data.jpa.repository.JpaRepository;

public interface TripRepository extends JpaRepository<Trip, Long> {
}
"""
with open(f"{trip_base}/repository/TripRepository.java", "w") as f: f.write(trip_repo)

# 3. Update TripService to use Repository
trip_svc_file = f"{trip_base}/service/TripService.java"
with open(trip_svc_file, "r") as f: content = f.read()

# Add repository injection and saving
if "import com.tripforge.tripservice.dto.*;" in content:
    content = content.replace(
        "import com.tripforge.tripservice.dto.*;",
        "import com.tripforge.tripservice.dto.*;\nimport com.tripforge.tripservice.entity.Trip;\nimport com.tripforge.tripservice.repository.TripRepository;"
    )

if "private RestTemplate restTemplate;" in content:
    content = content.replace(
        "private RestTemplate restTemplate;",
        "private RestTemplate restTemplate;\n    @Autowired\n    private TripRepository tripRepository;"
    )

if "return new TripResponse(" in content:
    save_logic = """        // 6. Persist Trip
        Trip tripEntity = new Trip();
        tripEntity.setDestination(request.destination);
        tripEntity.setStartDate(request.startDate);
        tripEntity.setEndDate(request.endDate);
        tripEntity.setBudget(request.budget);
        tripEntity.setNumTravelers(request.numTravelers);
        tripEntity.setInterests(request.interests);
        tripRepository.save(tripEntity);

        return new TripResponse("""
    content = content.replace("return new TripResponse(", save_logic)

with open(trip_svc_file, "w") as f: f.write(content)

print("Entities and Repositories implemented.")
