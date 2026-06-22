package com.tripforge.apigateway.config;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.cloud.gateway.route.RouteLocator;
import org.springframework.context.ApplicationListener;
import org.springframework.lang.NonNull;
import org.springframework.stereotype.Component;

import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.URL;

/**
 * PHASE 8 — Startup Diagnostics Logger
 *
 * Prints a formatted diagnostics block to the log when the gateway is
 * fully started and ready to accept traffic.
 */
@Component
public class StartupDiagnosticsLogger implements ApplicationListener<ApplicationReadyEvent> {

    private static final Logger log = LoggerFactory.getLogger(StartupDiagnosticsLogger.class);

    private final RouteLocator routeLocator;

    @Value("${server.port:8080}")
    private int serverPort;

    @Value("${eureka.client.serviceUrl.defaultZone:http://eureka-server:8761/eureka/}")
    private String eurekaUrl;

    public StartupDiagnosticsLogger(RouteLocator routeLocator) {
        this.routeLocator = routeLocator;
    }

    @Override
    public void onApplicationEvent(@NonNull ApplicationReadyEvent event) {
        // Run health checks on startup
        String eurekaStatus = checkHttp(eurekaUrl.replace("/eureka/", "/actuator/health"));
        if (eurekaStatus.startsWith("OFFLINE")) {
            eurekaStatus = checkHttp(eurekaUrl);
        }
        String dbStatus = checkSocket("postgres", 5432);
        String redisStatus = checkSocket("redis", 6379);
        String mlStatus = checkHttp("http://ml-service:8000/health");

        StringBuilder sb = new StringBuilder();
        sb.append("\n");
        sb.append("╔══════════════════════════════════════════════════════════════╗\n");
        sb.append("║        TripForge API Gateway — Startup Diagnostics          ║\n");
        sb.append("╠══════════════════════════════════════════════════════════════╣\n");
        sb.append(String.format("║  Gateway Status  : RUNNING on port %-26d ║%n", serverPort));
        sb.append(String.format("║  Eureka Status   : %-42s ║%n", eurekaStatus));
        sb.append(String.format("║  Database Status : %-42s ║%n", dbStatus));
        sb.append(String.format("║  Redis Status    : %-42s ║%n", redisStatus));
        sb.append(String.format("║  ML Service      : %-42s ║%n", mlStatus));
        sb.append(String.format("║  Eureka URL      : %-42s ║%n", truncate(eurekaUrl, 42)));
        sb.append("║  Health Endpoint : /actuator/health                         ║\n");
        sb.append("║  CORS            : Configured for all origins               ║\n");
        sb.append("╠══════════════════════════════════════════════════════════════╣\n");
        sb.append("║  Registered Routes:                                         ║\n");

        try {
            routeLocator.getRoutes()
                    .collectList()
                    .block()
                    .forEach(route -> {
                        String routeId = truncate(route.getId(), 20);
                        String predicate = truncate(route.getPredicate().toString(), 36);
                        sb.append(String.format("║    ► %-20s  %s%n",
                                routeId,
                                padRight(predicate, 36) + " ║"));
                    });
        } catch (Exception e) {
            sb.append("║    (route listing unavailable — check Eureka connectivity)  ║\n");
        }
        sb.append("╚══════════════════════════════════════════════════════════════╝\n");

        log.info(sb.toString());
    }

    private String checkSocket(String host, int port) {
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress(host, port), 1000);
            return "ONLINE (Port " + port + ")";
        } catch (Exception e) {
            return "OFFLINE";
        }
    }

    private String checkHttp(String urlStr) {
        try {
            URL url = new URL(urlStr);
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setConnectTimeout(1000);
            conn.setReadTimeout(1000);
            int code = conn.getResponseCode();
            if (code >= 200 && code < 400) {
                return "ONLINE (Status " + code + ")";
            }
            return "DEGRADED (Status " + code + ")";
        } catch (Exception e) {
            return "OFFLINE";
        }
    }

    private static String truncate(String s, int max) {
        if (s == null) return "";
        return s.length() > max ? s.substring(0, max - 1) + "…" : s;
    }

    private static String padRight(String s, int len) {
        if (s.length() >= len) return s;
        return s + " ".repeat(len - s.length());
    }
}
