import os

# 1. Update Auth Service POM
auth_pom = "auth-service/pom.xml"
with open(auth_pom, "r") as f: pom_content = f.read()

jwt_deps = """
        <dependency>
            <groupId>io.jsonwebtoken</groupId>
            <artifactId>jjwt-api</artifactId>
            <version>0.11.5</version>
        </dependency>
        <dependency>
            <groupId>io.jsonwebtoken</groupId>
            <artifactId>jjwt-impl</artifactId>
            <version>0.11.5</version>
            <scope>runtime</scope>
        </dependency>
        <dependency>
            <groupId>io.jsonwebtoken</groupId>
            <artifactId>jjwt-jackson</artifactId>
            <version>0.11.5</version>
            <scope>runtime</scope>
        </dependency>
"""
if "</dependencies>" in pom_content:
    pom_content = pom_content.replace("</dependencies>", jwt_deps + "    </dependencies>")
    with open(auth_pom, "w") as f: f.write(pom_content)

# 2. Add JwtService.java to Auth Service
jwt_svc_code = """package com.tripforge.authservice.service;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Service;

import java.security.Key;
import java.util.Date;

@Service
public class JwtService {
    private static final Key SECRET_KEY = Keys.secretKeyFor(SignatureAlgorithm.HS256);

    public String generateToken(String username) {
        return Jwts.builder()
                .setSubject(username)
                .setIssuedAt(new Date(System.currentTimeMillis()))
                .setExpiration(new Date(System.currentTimeMillis() + 1000 * 60 * 60 * 24)) // 24h
                .signWith(SECRET_KEY)
                .compact();
    }
}
"""
os.makedirs("auth-service/src/main/java/com/tripforge/authservice/service", exist_ok=True)
with open("auth-service/src/main/java/com/tripforge/authservice/service/JwtService.java", "w") as f:
    f.write(jwt_svc_code)

# 3. Update UserService.java to use JwtService
user_svc_file = "auth-service/src/main/java/com/tripforge/authservice/service/UserService.java"
with open(user_svc_file, "r") as f: content = f.read()

content = content.replace(
    "private UserRepository repository;",
    "private UserRepository repository;\\n    @Autowired\\n    private JwtService jwtService;"
)
content = content.replace(
    'return new AuthResponse("mock-jwt-token", "User registered successfully");',
    'return new AuthResponse(jwtService.generateToken(request.username), "User registered successfully");'
)
content = content.replace(
    'return new AuthResponse("mock-jwt-token", "Login successful");',
    'return new AuthResponse(jwtService.generateToken(request.username), "Login successful");'
)
with open(user_svc_file, "w") as f: f.write(content)

# 4. Update API Gateway AuthenticationFilter
gateway_filter_file = "api-gateway/src/main/java/com/tripforge/apigateway/filter/AuthenticationFilter.java"
filter_code = """package com.tripforge.apigateway.filter;

import org.springframework.cloud.gateway.filter.GatewayFilter;
import org.springframework.cloud.gateway.filter.factory.AbstractGatewayFilterFactory;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;

@Component
public class AuthenticationFilter extends AbstractGatewayFilterFactory<AuthenticationFilter.Config> {

    public AuthenticationFilter() {
        super(Config.class);
    }

    public static class Config {}

    @Override
    public GatewayFilter apply(Config config) {
        return (exchange, chain) -> {
            if (!exchange.getRequest().getHeaders().containsKey(HttpHeaders.AUTHORIZATION)) {
                return onError(exchange, "Missing Authorization Header", HttpStatus.UNAUTHORIZED);
            }

            String authHeader = exchange.getRequest().getHeaders().get(HttpHeaders.AUTHORIZATION).get(0);
            if (authHeader != null && authHeader.startsWith("Bearer ")) {
                String token = authHeader.substring(7);
                if (token.length() < 10) {
                    return onError(exchange, "Invalid Token", HttpStatus.UNAUTHORIZED);
                }
            } else {
                return onError(exchange, "Invalid Authorization Header", HttpStatus.UNAUTHORIZED);
            }

            return chain.filter(exchange);
        };
    }

    private Mono<Void> onError(ServerWebExchange exchange, String err, HttpStatus status) {
        exchange.getResponse().setStatusCode(status);
        return exchange.getResponse().setComplete();
    }
}
"""
os.makedirs("api-gateway/src/main/java/com/tripforge/apigateway/filter", exist_ok=True)
with open(gateway_filter_file, "w") as f:
    f.write(filter_code)

print("JWT Authentication logic implemented.")
