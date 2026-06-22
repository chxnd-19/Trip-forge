# 🌍 TripForge: AI-Powered Travel Microservices Orchestrator

**TripForge** is a production-grade, distributed travel engine that leverages AI to forge personalized travel packages. Built on a resilient microservices architecture, it orchestrates hotel selection, budget calculation, and financial splitting into a seamless, high-performance experience.

---

## 🚀 Key Features

- **🤖 AI-Driven Orchestration**: Chained 5-service flow (`Hotel` -> `ML` -> `Budget` -> `Split`) to assemble unified travel packages.
- **⚡ High-Performance Caching**: Redis-backed destination and hotel caching for sub-millisecond response times.
- **🛡️ Industrial Security**: Centralized JWT authentication via API Gateway with secure identity management.
- **🔄 Dynamic Pivot Flow**: Real-time AI re-ranking based on user feedback (Cheaper, Better Rated, Closer) with automated financial recalculation.
- **📊 Full Observability**: Structured logging across all components with global exception handling and graceful service degradation.
- **🍱 Modern UI**: High-fidelity React interface with glassmorphic aesthetics and interactive budget breakdowns.

---

## 🏗️ Architecture Explanation

TripForge follows a **Cloud-Native Microservices Architecture**:

1. **API Gateway**: The single entry point, handling routing, rate limiting, and JWT validation.
2. **Eureka Server**: Provides service discovery, allowing components to communicate without hardcoded IPs.
3. **Trip Service (The Conductor)**: Orchestrates business logic by calling downstream services via RestTemplate.
4. **ML Service (Python FastAPI)**: A specialized AI engine that ranks hotels based on complex user preferences.
5. **Business Services**: 
   - `Auth`: Identity management.
   - `Hotel`: Inventory and provider integration.
   - `Budget`: Financial planning and estimation.
   - `Split`: Cost-sharing calculations.
6. **Infrastructure**: PostgreSQL for persistent data and Redis for ephemeral high-speed caching.

---

## 🛠️ Tech Stack

### Backend (Java & Spring Boot)
- Java 17, Spring Boot 3.2, Spring Cloud (Eureka, Gateway)
- Spring Data JPA, Spring Security (JWT)
- PostgreSQL, Redis

### AI Engine (Python)
- FastAPI, Uvicorn, Python 3.9
- Scikit-learn (Ranking logic)

### Frontend (React)
- React 18, Vite
- Tailwind CSS, Lucide React
- Framer Motion (Animations)

### DevOps & Orchestration
- Docker, Docker Compose
- Multi-stage Docker Builds (Optimized images)

---

## ⚙️ Setup Instructions

### Prerequisites
- Docker & Docker Compose installed.
- Java 17 & Maven (for local development).

### Deployment
Launch the entire 11-service ecosystem with a single command:

```bash
docker-compose up --build
```

Access the platform:
- **Frontend**: [http://localhost](http://localhost)
- **API Gateway**: [http://localhost:8080](http://localhost:8080)
- **Eureka Dashboard**: [http://localhost:8761](http://localhost:8761)

---

## 📸 Screenshots

*(Add your beautiful UI screenshots here)*

---

## 📄 License
This project is licensed under the MIT License.
