using Microsoft.AspNetCore.Identity;

namespace appPrimeVideo.Data;

public static class IdentitySeed
{
    private static readonly string[] Roles = ["Administrador", "Consulta"];

    public static async Task InitializeAsync(IServiceProvider services, IConfiguration configuration)
    {
        using var scope = services.CreateScope();
        var roles = scope.ServiceProvider.GetRequiredService<RoleManager<IdentityRole>>();
        foreach (var role in Roles)
            if (!await roles.RoleExistsAsync(role))
                await roles.CreateAsync(new IdentityRole(role));

        var email = configuration["Identity:AdminEmail"];
        var password = configuration["Identity:AdminPassword"];
        if (!string.IsNullOrWhiteSpace(email) && !string.IsNullOrWhiteSpace(password))
        {
            var users = scope.ServiceProvider.GetRequiredService<UserManager<IdentityUser>>();
            var admin = await users.FindByEmailAsync(email);
            if (admin is null)
            {
                admin = new IdentityUser { UserName = email, Email = email, EmailConfirmed = true };
                var created = await users.CreateAsync(admin, password);
                if (!created.Succeeded)
                    throw new InvalidOperationException("No se pudo crear el administrador inicial: " + string.Join("; ", created.Errors.Select(e => e.Description)));
            }
            if (!await users.IsInRoleAsync(admin, "Administrador"))
                await users.AddToRoleAsync(admin, "Administrador");
        }
    }
}
