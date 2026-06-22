package com.tripforge.authservice.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Email;

public class RegisterRequest {
    @NotBlank(message = "Username is required")
    public String username;
    @NotBlank(message = "Password is required")
    public String password;
    @NotBlank(message = "Email is required")
    @Email(message = "Must be valid email")
    public String email;
}