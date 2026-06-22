package com.tripforge.authservice.dto;

/**
 * PHASE 15 — Extended auth response with refresh token.
 */
public class AuthResponse {
    public String token;
    public String refreshToken;
    public String message;
    public String username;
    public long expiresIn; // seconds

    public AuthResponse(String token, String message) {
        this.token = token;
        this.message = message;
    }

    public AuthResponse(String token, String refreshToken, String username, String message, long expiresIn) {
        this.token        = token;
        this.refreshToken = refreshToken;
        this.username     = username;
        this.message      = message;
        this.expiresIn    = expiresIn;
    }
}
