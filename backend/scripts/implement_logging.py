import os

java_services = [
    "api-gateway", "auth-service", "budget-service", 
    "eureka-server", "hotel-service", "split-service", "trip-service"
]

# 1. Global Exception Handler Template
exception_handler = """package com.tripforge.{svc_clean}.exception;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ExceptionHandler;

import java.util.HashMap;
import java.util.Map;

@ControllerAdvice
public class GlobalExceptionHandler {{
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Map<String, Object>> handleException(Exception e) {{
        log.error("Unhandled Exception: ", e); // Logs the full stack trace
        Map<String, Object> body = new HashMap<>();
        body.put("message", "An internal error occurred");
        body.put("error", e.getMessage());
        return new ResponseEntity<>(body, HttpStatus.INTERNAL_SERVER_ERROR);
    }}
}}
"""

# 2. RestTemplate Interceptor for Trip Service
interceptor_code = """package com.tripforge.tripservice.config;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.ClientHttpResponse;
import java.io.IOException;

public class LoggingInterceptor implements ClientHttpRequestInterceptor {
    private static final Logger log = LoggerFactory.getLogger(LoggingInterceptor.class);

    @Override
    public ClientHttpResponse intercept(HttpRequest request, byte[] body, ClientHttpRequestExecution execution) throws IOException {
        log.info("Inter-service Call: {} {} ", request.getMethod(), request.getURI());
        return execution.execute(request, body);
    }
}
"""

for svc in java_services:
    svc_clean = svc.replace("-", "")
    pkg_path = f"{svc}/src/main/java/com/tripforge/{svc_clean}"
    
    # Add Exception Handler
    os.makedirs(f"{pkg_path}/exception", exist_ok=True)
    with open(f"{pkg_path}/exception/GlobalExceptionHandler.java", "w") as f:
        f.write(exception_handler.format(svc_clean=svc_clean))
    
    print(f"Added GlobalExceptionHandler to {svc}")

# Add Interceptor to Trip Service
trip_pkg = "trip-service/src/main/java/com/tripforge/tripservice"
os.makedirs(f"{trip_pkg}/config", exist_ok=True)
with open(f"{trip_pkg}/config/LoggingInterceptor.java", "w") as f:
    f.write(interceptor_code)

# Register Interceptor
app_file = f"{trip_pkg}/TripServiceApplication.java"
if os.path.exists(app_file):
    with open(app_file, "r") as f: content = f.read()
    if "public RestTemplate restTemplate()" in content:
        content = content.replace(
            "return new RestTemplate();",
            "RestTemplate rt = new RestTemplate();\\n        rt.getInterceptors().add(new com.tripforge.tripservice.config.LoggingInterceptor());\\n        return rt;"
        )
        with open(app_file, "w") as f: f.write(content)

# 3. ML Service Logging Middleware
ml_main = "ml-service/main.py"
if os.path.exists(ml_main):
    with open(ml_main, "r") as f: ml_content = f.read()
    logging_middleware = """
@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    print(f"Path: {request.url.path} | Method: {request.method} | Time: {process_time:.4f}s")
    return response
"""
    if "app = FastAPI()" in ml_content:
        ml_content = ml_content.replace("app = FastAPI()", "app = FastAPI()\\n" + logging_middleware)
        with open(ml_main, "w") as f: f.write(ml_content)

print("Comprehensive logging implemented.")
