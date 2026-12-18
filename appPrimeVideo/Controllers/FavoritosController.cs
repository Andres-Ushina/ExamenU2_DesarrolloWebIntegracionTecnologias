using System.Security.Claims;
using appPrimeVideo.Data;
using appPrimeVideo.Data.DatabaseFirst;
using appPrimeVideo.Models;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace appPrimeVideo.Controllers;

[Authorize]
public sealed class FavoritosController(ApplicationDbContext identityDb, PrimeVideoGeneratedContext catalogDb) : Controller
{
    private string CurrentUserId => User.FindFirstValue(ClaimTypes.NameIdentifier)!;

    public async Task<IActionResult> Index()
    {
        var ids = await identityDb.Favoritos.AsNoTracking().Where(f => f.UsuarioId == CurrentUserId)
            .OrderByDescending(f => f.FechaRegistro).Select(f => f.ContenidoId).ToListAsync();
        var contents = await catalogDb.Contents.AsNoTracking().Where(c => ids.Contains(c.Id)).ToListAsync();
        ViewBag.FavoriteIds = ids.ToHashSet();
        return View(contents.OrderBy(c => ids.IndexOf(c.Id)).ToList());
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Agregar(int contenidoId)
    {
        if (!await catalogDb.Contents.AnyAsync(c => c.Id == contenidoId)) return NotFound();
        var userId = CurrentUserId;
        if (!await identityDb.Favoritos.AnyAsync(f => f.UsuarioId == userId && f.ContenidoId == contenidoId))
            identityDb.Favoritos.Add(new Favorito { UsuarioId = userId, ContenidoId = contenidoId, FechaRegistro = DateTime.UtcNow });
        await identityDb.SaveChangesAsync();
        return RedirectToAction("Details", "Catalogo", new { id = contenidoId });
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Quitar(int contenidoId)
    {
        var item = await identityDb.Favoritos.SingleOrDefaultAsync(f => f.UsuarioId == CurrentUserId && f.ContenidoId == contenidoId);
        if (item is not null) { identityDb.Favoritos.Remove(item); await identityDb.SaveChangesAsync(); }
        return RedirectToAction(nameof(Index));
    }
}
