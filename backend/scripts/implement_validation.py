import os

services = ["auth-service", "trip-service", "hotel-service", "budget-service", "split-service"]

# 1. ErrorResponse DTO
error_dto_code = """package com.tripforge.{service_name}.dto;

public class ErrorResponse {
    public String error;
    public int status;

    public ErrorResponse(String error, int status) {
        this.error = error;
        this.status = status;
    }
}
"""

# 2. GlobalExceptionHandler
exception_handler_code = """package com.tripforge.{service_name}.exception;

import com.tripforge.{service_name}.dto.ErrorResponse;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidationExceptions(MethodArgumentNotValidException ex) {
        String errorMessage = ex.getBindingResult().getFieldErrors().get(0).getDefaultMessage();
        return ResponseEntity.badRequest().body(new ErrorResponse(errorMessage, 400));
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleGeneralExceptions(Exception ex) {
        return ResponseEntity.internalServerError().body(new ErrorResponse("An internal error occurred.", 500));
    }
}
"""

for svc in services:
    pkg_base = svc.replace("-", "")
    dto_dir = f"{svc}/src/main/java/com/tripforge/{pkg_base}/dto"
    exc_dir = f"{svc}/src/main/java/com/tripforge/{pkg_base}/exception"
    
    os.makedirs(dto_dir, exist_ok=True)
    os.makedirs(exc_dir, exist_ok=True)
    
    with open(f"{dto_dir}/ErrorResponse.java", "w") as f:
        f.write(error_dto_code.replace("{service_name}", pkg_base))
        
    with open(f"{exc_dir}/GlobalExceptionHandler.java", "w") as f:
        f.write(exception_handler_code.replace("{service_name}", pkg_base))

# 3. Add Edge Case Validation in TripService
trip_svc_file = "trip-service/src/main/java/com/tripforge/tripservice/service/TripService.java"
with open(trip_svc_file, "r") as f:
    content = f.read()

# Add date check logic
if "LocalDate start = LocalDate.parse(request.startDate);" in content:
    date_check_logic = """        LocalDate start = LocalDate.parse(request.startDate);
        LocalDate end = LocalDate.parse(request.endDate);
        if (end.isBefore(start)) {
             throw new RuntimeException("End date cannot be before start date");
        }"""
    content = content.replace("LocalDate start = LocalDate.parse(request.startDate);\n        LocalDate end = LocalDate.parse(request.endDate);", date_check_logic)

with open(trip_svc_file, "w") as f:
    f.write(content)

print("Global exception handling and edge-case validation implemented.")
