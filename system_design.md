# 🏗️ TripForge: System Design & Architecture

**TripForge** is architected as a highly resilient, event-driven (simulated), and AI-orchestrated microservices ecosystem. It is designed to handle the complexity of travel planning by decomposing the problem into specialized, independent units.

---

## 🏛️ 1. Microservices Architecture

TripForge follows the **Sidecar/Discovery Pattern**, ensuring that every component is decoupled and independently scalable:

- **Service Registry (Eureka)**: The central "phonebook." Every service registers its location here, allowing the system to be elastic without hardcoded IP addresses.
- **API Gateway (Sentinel)**: The single entry point. It handles centralized concerns like JWT security, routing, and rate limiting.
- **The Orchestrator (Trip Service)**: The "brain" of the operation. It manages the long-running process of forging a trip by coordinating between downstream specialized services.
- **Specialized Business Services**: Each service (`Auth`, `Hotel`, `Budget`, `Split`) owns a single business domain and its own database (simulated), following the **Database-per-Service** pattern.

---

## 🔄 2. Data Flow: The "Forging" Chain

When a user clicks "Forge Trip," the data flows through a sophisticated 5-step synchronous chain:

1. **Request Ingress**: The Frontend sends a request to the API Gateway. The Gateway validates the JWT and routes it to the Trip Service.
2. **Hotel Selection**: The Trip Service calls the Hotel Service to fetch a "raw pool" of available stays for the destination.
3. **AI Refinement (ML Call)**: The raw pool is sent to the ML Service. The AI ranks the hotels based on the user's budget and style.
4. **Financial Blueprinting**: The Trip Service calls the Budget Service to calculate a full breakdown (food, transport, attractions) and then calls the Split Service to determine the per-person share.
5. **Unified Response**: The Trip Service assembles these pieces into a single `TripResponse` and returns it through the Gateway.

---

## 🤖 3. ML Integration: The Ranking Engine

Unlike monolithic apps, TripForge treats AI as a **first-class microservice**:

- **Technology**: Built with **Python FastAPI** for high-concurrency and sub-millisecond AI inference.
- **Logic**: The ML engine uses a weighted scoring algorithm to match hotels to the user's "Financial Profile." 
- **The Pivot Loop**: When a user selects "Better Rating" or "Cheaper" in the UI, the system triggers a feedback loop back to the ML service, which dynamically adjusts its weights and re-ranks the trip in real-time.

---

## 📈 4. Scaling Possibilities

TripForge is built for **Horizontal Scalability**:

- **Elastic Services**: Because every service is stateless and registered with Eureka, we can spin up 10 instances of the `ml-service` or `hotel-service` during peak travel seasons, and the Gateway will automatically load-balance between them.
- **Infrastructure Scaling**: Using Docker Compose (and eventually Kubernetes), the system can scale the PostgreSQL and Redis layers independently to handle millions of user trips.
- **Asynchronous Evolution**: The current synchronous REST flow can be easily evolved into an **Event-Driven Architecture** (using Kafka or RabbitMQ) for even higher throughput.

---

## 🚀 Summary
TripForge is more than a travel app—it is a blueprint for modern, AI-integrated distributed systems. It combines the reliability of Java/Spring Boot with the agility of Python AI to deliver a state-of-the-art user experience.
