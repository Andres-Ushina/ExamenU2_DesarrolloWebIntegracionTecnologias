using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Design;
using appPrimeVideo.Data;

namespace appPrimeVideo.Data.DatabaseFirst;

public sealed class PrimeVideoGeneratedContextFactory : IDesignTimeDbContextFactory<PrimeVideoGeneratedContext>
{
    public PrimeVideoGeneratedContext CreateDbContext(string[] args)
    {
        return new PrimeVideoGeneratedContext(new DbContextOptionsBuilder<PrimeVideoGeneratedContext>()
            .UseNpgsql(DatabaseConnection.Get()).Options);
    }
}
