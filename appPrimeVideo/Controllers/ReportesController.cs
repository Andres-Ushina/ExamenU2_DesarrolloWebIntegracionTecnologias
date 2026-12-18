using appPrimeVideo.Data.DatabaseFirst;
using appPrimeVideo.Models.Catalogo;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace appPrimeVideo.Controllers;

[Authorize(Roles = "Administrador")]
public sealed class ReportesController(PrimeVideoGeneratedContext db) : Controller
{
    public async Task<IActionResult> Index()
    {
        var distribucion = await db.Contents.AsNoTracking()
            .GroupBy(c => c.ContentType)
            .Select(g => new DistribucionTipo(g.Key, g.Count()))
            .OrderByDescending(x => x.Cantidad).ToListAsync();

        var anios = await db.Contents.AsNoTracking().Where(c => c.ReleaseYear != null)
            .GroupBy(c => c.ReleaseYear!.Value)
            .Select(g => new ContenidoPorAnio(g.Key, g.Count()))
            .OrderByDescending(x => x.Cantidad).ThenByDescending(x => x.Anio).Take(5).ToListAsync();

        return View(new ReportesViewModel { Distribucion = distribucion, Anios = anios });
    }
}
