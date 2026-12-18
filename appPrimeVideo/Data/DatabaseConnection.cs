using Microsoft.Extensions.Configuration;

namespace appPrimeVideo.Data;

internal static class DatabaseConnection
{
    public static string Get()
    {
        var configuration = new ConfigurationBuilder()
            .SetBasePath(Directory.GetCurrentDirectory())
            .AddJsonFile("appsettings.json", optional: true)
            .AddEnvironmentVariables()
            .Build();
        return Environment.GetEnvironmentVariable("PRIMEVIDEO_IDENTITY_CONNECTION")
            ?? configuration.GetConnectionString("IdentityConnection")
            ?? "Host=localhost;Database=primevideodb;Username=postgres;Password=CHANGE_ME";
    }
}
