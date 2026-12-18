using appPrimeVideo.Models;
using Microsoft.AspNetCore.Identity.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore;

namespace appPrimeVideo.Data;

public sealed class ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
    : IdentityDbContext(options)
{
    public DbSet<Favorito> Favoritos => Set<Favorito>();

    protected override void OnModelCreating(ModelBuilder builder)
    {
        base.OnModelCreating(builder);
        builder.Entity<Favorito>(entity =>
        {
            entity.ToTable("Favoritos");
            entity.HasKey(f => f.Id);
            entity.Property(f => f.FechaRegistro).HasDefaultValueSql("CURRENT_TIMESTAMP");
            entity.HasIndex(f => new { f.UsuarioId, f.ContenidoId }).IsUnique();
            entity.HasOne(f => f.Usuario).WithMany().HasForeignKey(f => f.UsuarioId)
                .OnDelete(DeleteBehavior.Cascade);
        });
    }
}
