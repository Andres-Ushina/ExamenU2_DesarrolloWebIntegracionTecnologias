from pathlib import Path
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = next((Path.home() / "Desktop" / "SeptimoSemestre").glob("EXAMEN_U2_*/Examen_U2_*.docx"))
OUT = ROOT / "InformeTecnicoPrimeVideo.docx"
MEDIA = ROOT / "template_media"

doc = Document(TEMPLATE)
if "Caption" not in [style.name for style in doc.styles]:
    caption_style = doc.styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
    caption_style.font.name = "Arial"
    caption_style.font.size = Pt(9)
    caption_style.font.italic = True

# Keep the ESPE cover page and remove stale body screenshots (one contained credentials).
for paragraph in list(doc.paragraphs[17:]):
    paragraph._element.getparent().remove(paragraph._element)
for table in list(doc.tables):
    table._element.getparent().remove(table._element)
for paragraph in doc.paragraphs:
    if "ExamenU2" in paragraph.text:
        paragraph.text = paragraph.text.replace("ExamenU2", "Examen U2 - PrimeVideo")

def shade_cell(cell, fill="F0F3F7"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)

def add_code(text):
    table = doc.add_table(rows=1, cols=1)
    table.autofit = True
    cell = table.cell(0, 0)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    shade_cell(cell)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = Inches(.05)
    token_re = re.compile(r'("[^"\n]*"|//[^\n]*|\b(?:using|public|private|sealed|class|async|await|var|return|new|if|foreach|select|from|where|group|by|orderby|descending|take|throw|await)\b)')
    for line in text.strip("\n").splitlines():
        matches = list(token_re.finditer(line))
        pos = 0
        if not matches:
            run = p.add_run(line)
            run.font.name = "Consolas"; run.font.size = Pt(8)
        else:
            for match in matches:
                if match.start() > pos:
                    run = p.add_run(line[pos:match.start()]); run.font.name = "Consolas"; run.font.size = Pt(8)
                run = p.add_run(match.group())
                run.font.name = "Consolas"; run.font.size = Pt(8)
                run.font.color.rgb = RGBColor(0, 91, 150) if match.group().startswith('"') else RGBColor(0, 115, 73) if match.group().startswith('//') else RGBColor(130, 60, 160)
                pos = match.end()
            if pos < len(line):
                run = p.add_run(line[pos:]); run.font.name = "Consolas"; run.font.size = Pt(8)
        p.add_run().add_break()
    doc.add_paragraph("Fuente: implementación del proyecto.", style="Caption")

def heading(text, level=1):
    doc.add_heading(text, level=level)

def para(text):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    return p

def figure(filename, caption, width=6.15):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(MEDIA / filename), width=Inches(width))
    c = doc.add_paragraph(caption, style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_page_break()
heading("1. Objetivo")
para("Desarrollar una aplicación web MVC inspirada en Prime Video, conectada a PostgreSQL mediante Entity Framework Core, con catálogo audiovisual, consultas LINQ, autenticación y roles de usuario, TOTP y una migración Code First para favoritos.")

heading("2. Desarrollo y evidencias")
heading("2.1. Base de datos y Database First", 2)
para("Se trabajó sobre la base primevideodb y el script PostgreSQL entregado. El esquema comercial contiene siete tablas: content, person, genre, country, content_person, content_genre y content_country. El contexto y las entidades Database First se generaron desde el esquema real.")
add_code("""psql -U admin -d primevideodb -f Database/PrimeVideoDB_PostgreSQL.sql
dotnet ef dbcontext scaffold $env:PRIMEVIDEO_IDENTITY_CONNECTION Npgsql.EntityFrameworkCore.PostgreSQL --context PrimeVideoGeneratedContext --context-dir Data/DatabaseFirst --output-dir Models/DatabaseFirst --namespace appPrimeVideo.Models.DatabaseFirst --context-namespace appPrimeVideo.Data.DatabaseFirst --no-onconfiguring --schema public""")
para("Contexto generado: Data/DatabaseFirst/PrimeVideoGeneratedContext.cs. Entidades generadas: Models/DatabaseFirst. El contexto de Identity es independiente y se encuentra en Data/ApplicationDbContext.cs.")
figure("image3.png", "Figura 1. Definición SQL de las tablas comerciales del catálogo.")
figure("figure_tables.png", "Figura 2. Las siete tablas comerciales visibles en PostgreSQL.")
figure("image5.png", "Figura 3. Relaciones entre contenido, personas, países y géneros.")

heading("2.2. Catálogo de PrimeVideo", 2)
para("CatalogoController consulta el contexto generado. El listado permite filtrar por título y tipo de contenido; los detalles cargan géneros, países y créditos de personas relacionados.")
add_code("""var query = db.Contents.AsNoTracking();
if (!string.IsNullOrWhiteSpace(q))
    query = query.Where(c => EF.Functions.ILike(c.Title, $\"%{q.Trim()}%\"));
if (!string.IsNullOrWhiteSpace(tipo))
    query = query.Where(c => c.ContentType == tipo);
return View(await query.OrderBy(c => c.Title).Take(250).ToListAsync());""")
para("Archivo: Controllers/CatalogoController.cs. La captura funcional del catálogo se incorporará una vez habilitada la lectura de las tablas para el usuario de conexión.")

heading("2.3. Reportes LINQ", 2)
para("El reporte A agrupa por tipo y cuenta los registros. El reporte B excluye los años nulos, agrupa por año, ordena por cantidad y devuelve los cinco primeros.")
add_code("""var distribucion = await db.Contents.AsNoTracking()
    .GroupBy(c => c.ContentType)
    .Select(g => new DistribucionTipo(g.Key, g.Count()))
    .OrderByDescending(x => x.Cantidad).ToListAsync();""")
add_code("""var anios = await db.Contents.AsNoTracking()
    .Where(c => c.ReleaseYear != null)
    .GroupBy(c => c.ReleaseYear!.Value)
    .Select(g => new ContenidoPorAnio(g.Key, g.Count()))
    .OrderByDescending(x => x.Cantidad).ThenByDescending(x => x.Anio)
    .Take(5).ToListAsync();""")
para("Archivo: Controllers/ReportesController.cs. Operadores: AsNoTracking, GroupBy, Select, Count, OrderByDescending, ThenByDescending y Take. Los resultados se muestran en tablas HTML en Views/Reportes/Index.cshtml.")
para("La tabla de resultados y su evidencia visual se completarán al otorgar SELECT al usuario de aplicación; la base rechaza actualmente esa consulta.")

heading("2.4. ASP.NET Core Identity y roles", 2)
para("Identity usa ApplicationDbContext y Npgsql. Al iniciar, la aplicación aplica las migraciones y crea los roles Administrador y Consulta. AdministracionController, protegido por rol Administrador, permite asignar de forma controlada uno de esos roles a cada usuario.")
add_code("""builder.Services.AddDefaultIdentity<IdentityUser>()
    .AddRoles<IdentityRole>()
    .AddEntityFrameworkStores<ApplicationDbContext>();
app.UseAuthentication();
app.UseAuthorization();
app.MapRazorPages();""")
add_code("""[Authorize(Roles = \"Administrador\")]
public sealed class ReportesController(PrimeVideoGeneratedContext db) : Controller""")
add_code("""foreach (var role in new[] { \"Administrador\", \"Consulta\" })
    if (!await roles.RoleExistsAsync(role))
        await roles.CreateAsync(new IdentityRole(role));""")
para("Las páginas estándar de registro, inicio de sesión y administración de cuenta se sirven desde la interfaz oficial de Identity. En este entorno no se generaron copias locales de todas las páginas bajo Areas/Identity/Pages porque el scaffolder no pudo resolver el contexto con el SDK instalado.")

heading("2.5. Autenticación multifactor", 2)
para("La interfaz predeterminada de Identity incluye la administración de autenticación de dos factores en Mi cuenta > Autenticación de dos factores, con soporte para aplicaciones TOTP. Falta registrar y validar un autenticador en la instancia PostgreSQL de la evaluación para adjuntar evidencia de la prueba.")

heading("2.6. Migración Code First", 2)
para("Favorito se incorpora al contexto ApplicationDbContext, separado del modelo comercial Database First. La migración IdentityAndFavorites incluye las tablas de Identity y Favoritos; Favoritos almacena Id, UsuarioId, ContenidoId y FechaRegistro.")
add_code("""dotnet ef migrations add IdentityAndFavorites --context ApplicationDbContext
dotnet ef database update --context ApplicationDbContext""")
para("La migración está generada en Data/Migrations/Identity. Su aplicación está pendiente porque el usuario admin no tiene CREATE en el esquema public; también falta SELECT sobre las siete tablas comerciales.")
add_code("""public sealed class Favorito
{
    public int Id { get; set; }
    public string UsuarioId { get; set; } = string.Empty;
    public int ContenidoId { get; set; }
    public DateTime FechaRegistro { get; set; } = DateTime.UtcNow;
}""")

heading("3. Conclusiones")
para("Se implementaron la aplicación MVC, el contexto y las entidades Database First generadas desde PostgreSQL, el catálogo filtrable, los reportes LINQ, Identity con roles, la interfaz TOTP y la entidad Favorito con migración Code First. El proyecto compila en .NET 10.")
heading("Limitaciones pendientes", 2)
para("La migración aún no se ha reflejado en PostgreSQL: hacen falta permisos USAGE y CREATE sobre public para admin, además de SELECT sobre las tablas comerciales. No se generaron archivos locales de scaffolding para todas las páginas Identity; SMTP y Google no se implementaron. La plantilla original contenía capturas de otra versión y credenciales locales; se conservaron la portada y las evidencias del esquema, y se excluyeron esas capturas.")

# Use a neutral institutional footer instead of the stale page count in the draft template.
for section in doc.sections:
    footer = section.footer
    if footer.paragraphs:
        footer.paragraphs[0].text = "ESPE · Desarrollo web para integración de tecnologías · PrimeVideo"
        footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in footer.paragraphs[0].runs:
            run.font.size = Pt(8)

doc.core_properties.title = "Informe técnico - PrimeVideo"
doc.core_properties.subject = "Examen U2 - Desarrollo web para integración de tecnologías"
doc.core_properties.author = "Ushiña Andrés"
doc.save(OUT)
print(OUT)
