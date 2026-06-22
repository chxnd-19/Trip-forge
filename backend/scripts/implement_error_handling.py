import os

java_services = [
    "api-gateway", "auth-service", "budget-service", 
    "eureka-server", "hotel-service", "split-service", "trip-service"
]

# 1. Error Response DTO
error_dto = """package com.tripforge.{svc_clean}.dto;

import java.time.LocalDateTime;

public class ErrorResponse {{
    public LocalDateTime timestamp = LocalDateTime.now();
    public int status;
    public String message;
    public String path;

    public ErrorResponse(int status, String message, String path) {{
        this.status = status;
        this.message = message;
        this.path = path;
    }}
}}
"""

# 2. Sophisticated Exception Handler
exception_handler = """package com.tripforge.{svc_clean}.exception;

import com.tripforge.{svc_clean}.dto.ErrorResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.context.request.WebRequest;

import java.util.stream.Collectors;

@ControllerAdvice
public class GlobalExceptionHandler {{
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleAllExceptions(Exception ex, WebRequest request) {{
        log.error("Unhandled Exception: ", ex);
        ErrorResponse res = new ErrorResponse(
            HttpStatus.INTERNAL_SERVER_ERROR.value(),
            "An unexpected error occurred: " + ex.getMessage(),
            request.getDescription(false)
        );
        return new ResponseEntity<>(res, HttpStatus.INTERNAL_SERVER_ERROR);
    }}

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidationExceptions(MethodArgumentNotValidException ex, WebRequest request) {{
        String errors = ex.getBindingResult().getFieldErrors().stream()
                .map(e -> e.getField() + ": " + e.getDefaultMessage())
                .collect(Collectors.joining(", "));
        
        ErrorResponse res = new ErrorResponse(
            HttpStatus.BAD_REQUEST.value(),
            "Validation Failed: " + errors,
            request.getDescription(false)
        );
        return new ResponseEntity<>(res, HttpStatus.BAD_REQUEST);
    }}
}}
"""

for svc in java_services:
    svc_clean = svc.replace("-", "")
    pkg_path = f"{svc}/src/main/java/com/tripforge/{svc_clean}"
    
    # Add ErrorResponse DTO
    os.makedirs(f"{pkg_path}/dto", exist_ok=True)
    with open(f"{pkg_path}/dto/ErrorResponse.java", "w") as f:
        f.write(error_dto.format(svc_clean=svc_clean))
        
    # Add Sophisticated GlobalExceptionHandler
    os.makedirs(f"{pkg_path}/exception", exist_ok=True)
    with open(f"{pkg_path}/exception/GlobalExceptionHandler.java", "w") as f:
        f.write(exception_handler.format(svc_clean=svc_clean))
    
    print(f"Implemented standardized error handling in {svc}")

print("Global exception handling standardization complete.")
