using appPrimeVideo.Data.DatabaseFirst;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace appPrimeVideo.Controllers;

[Authorize]
public sealed class CatalogoController(PrimeVideoGeneratedContext db) : Controller
{
    public async Task<IActionResult> Index(string? q, string? tipo)
    {
        var query = db.Contents.AsNoTracking();
        if (!string.IsNullOrWhiteSpace(q)) query = query.Where(c => EF.Functions.ILike(c.Title, $"%{q.Trim()}%"));
        if (!string.IsNullOrWhiteSpace(tipo)) query = query.Where(c => c.ContentType == tipo);
        ViewData["Query"] = q;
        ViewData["Tipo"] = tipo;
        ViewData["Total"] = await db.Contents.CountAsync();
        return View(await query.OrderBy(c => c.Title).Take(250).ToListAsync());
    }

    public async Task<IActionResult> Details(int id)
    {
        var contenido = await db.Contents.AsNoTracking()
            .Include(c => c.ContentPeople).ThenInclude(cp => cp.Person)
            .Include(c => c.Genres)
            .Include(c => c.Countries)
            .FirstOrDefaultAsync(c => c.Id == id);
        return contenido is null ? NotFound() : View(contenido);
    }
}
