$services = @(
    @{ name="eureka-server"; dependencies="cloud-eureka-server" },
    @{ name="api-gateway"; dependencies="cloud-gateway,cloud-eureka" },
    @{ name="auth-service"; dependencies="web,data-jpa,postgresql,cloud-eureka" },
    @{ name="trip-service"; dependencies="web,data-jpa,postgresql,cloud-eureka" },
    @{ name="hotel-service"; dependencies="web,data-jpa,postgresql,cloud-eureka" },
    @{ name="budget-service"; dependencies="web,data-jpa,postgresql,cloud-eureka" },
    @{ name="split-service"; dependencies="web,data-jpa,postgresql,cloud-eureka" }
)

foreach ($service in $services) {
    $name = $service.name
    $deps = $service.dependencies
    $url = "https://start.spring.io/starter.zip?type=maven-project&language=java&bootVersion=3.2.4&baseDir=$name&groupId=com.tripforge&artifactId=$name&name=$name&description=$name&packageName=com.tripforge.$name&packaging=jar&javaVersion=17&dependencies=$deps"
    Write-Host "Downloading $name..."
    Invoke-WebRequest -Uri $url -OutFile "$name.zip"
    Expand-Archive -Path "$name.zip" -DestinationPath . -Force
    Remove-Item "$name.zip"
}
