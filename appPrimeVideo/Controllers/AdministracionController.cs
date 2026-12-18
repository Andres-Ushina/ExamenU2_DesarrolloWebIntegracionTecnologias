using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;

namespace appPrimeVideo.Controllers;

[Authorize(Roles = "Administrador")]
public sealed class AdministracionController(UserManager<IdentityUser> users, RoleManager<IdentityRole> roles) : Controller
{
    public async Task<IActionResult> Index()
    {
        var list = new List<UsuarioRolViewModel>();
        foreach (var user in users.Users.OrderBy(x => x.Email))
            list.Add(new(user.Id, user.Email ?? "(sin correo)", string.Join(", ", await users.GetRolesAsync(user))));
        ViewBag.Roles = roles.Roles.Select(r => r.Name).Where(n => n != null).ToArray();
        return View(list);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Asignar(string userId, string role)
    {
        if (role is not ("Administrador" or "Consulta") || !await roles.RoleExistsAsync(role)) return BadRequest();
        var user = await users.FindByIdAsync(userId);
        if (user is null) return NotFound();
        var current = await users.GetRolesAsync(user);
        if (current.Count > 0) await users.RemoveFromRolesAsync(user, current);
        var result = await users.AddToRoleAsync(user, role);
        if (!result.Succeeded) TempData["Error"] = string.Join(" ", result.Errors.Select(e => e.Description));
        return RedirectToAction(nameof(Index));
    }
}

public sealed record UsuarioRolViewModel(string Id, string Correo, string Roles);
