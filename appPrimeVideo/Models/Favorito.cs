using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Identity;

namespace appPrimeVideo.Models;

public sealed class Favorito
{
    public int Id { get; set; }

    [Required]
    public string UsuarioId { get; set; } = string.Empty;

    [Required]
    public int ContenidoId { get; set; }

    public DateTime FechaRegistro { get; set; } = DateTime.UtcNow;

    public IdentityUser? Usuario { get; set; }
}
