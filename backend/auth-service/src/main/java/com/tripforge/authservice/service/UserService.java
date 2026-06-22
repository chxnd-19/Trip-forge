package com.tripforge.authservice.service;

import com.tripforge.authservice.repository.UserRepository;
import com.tripforge.authservice.dto.RegisterRequest;
import com.tripforge.authservice.dto.LoginRequest;
import com.tripforge.authservice.dto.AuthResponse;
import com.tripforge.authservice.entity.User;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

/**
 * PHASE 15 — BCrypt password hashing, proper auth validation, refresh tokens.
 */
@Service
public class UserService {

    private static final Logger log = LoggerFactory.getLogger(UserService.class);

    private final UserRepository repository;
    private final JwtService jwtService;
    private final PasswordEncoder passwordEncoder;

    public UserService(UserRepository repository,
                       JwtService jwtService,
                       PasswordEncoder passwordEncoder) {
        this.repository      = repository;
        this.jwtService      = jwtService;
        this.passwordEncoder = passwordEncoder;
    }

    public AuthResponse register(RegisterRequest request) {
        if (repository.findByUsername(request.username).isPresent()) {
            throw new IllegalArgumentException("Username already taken");
        }
        if (repository.findByEmail(request.email).isPresent()) {
            throw new IllegalArgumentException("Email already registered");
        }

        User user = new User();
        user.setUsername(request.username);
        user.setPassword(passwordEncoder.encode(request.password));
        user.setEmail(request.email);
        repository.save(user);
        log.info("New user registered: {}", request.username);

        String access  = jwtService.generateAccessToken(request.username);
        String refresh = jwtService.generateRefreshToken(request.username);
        return new AuthResponse(access, refresh, request.username, "Registration successful", 3600);
    }

    public AuthResponse login(LoginRequest request) {
        User user = repository.findByUsername(request.username)
                .orElseThrow(() -> new IllegalArgumentException("Invalid credentials"));

        if (!passwordEncoder.matches(request.password, user.getPassword())) {
            throw new IllegalArgumentException("Invalid credentials");
        }

        log.info("User logged in: {}", request.username);
        String access  = jwtService.generateAccessToken(request.username);
        String refresh = jwtService.generateRefreshToken(request.username);
        return new AuthResponse(access, refresh, request.username, "Login successful", 3600);
    }

    public AuthResponse refreshToken(String refreshToken) {
        if (!jwtService.isTokenValid(refreshToken)) {
            throw new IllegalArgumentException("Refresh token is expired or invalid");
        }
        String username = jwtService.extractUsername(refreshToken);
        String newAccess  = jwtService.generateAccessToken(username);
        String newRefresh = jwtService.generateRefreshToken(username);
        return new AuthResponse(newAccess, newRefresh, username, "Token refreshed", 3600);
    }
}
