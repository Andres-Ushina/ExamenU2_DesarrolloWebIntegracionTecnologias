from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Preformatted, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "template_media"
OUT = ROOT / "InformeTecnicoPrimeVideo.pdf"
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=17, leading=22, alignment=TA_CENTER, textColor=colors.HexColor("#006341"), spaceAfter=20))
styles.add(ParagraphStyle(name="CoverMeta", parent=styles["Normal"], fontName="Helvetica", fontSize=10.5, leading=17, leftIndent=45, rightIndent=30, spaceAfter=4))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#006341"), spaceBefore=8, spaceAfter=9, keepWithNext=True))
styles.add(ParagraphStyle(name="Subsection", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=colors.HexColor("#174A72"), spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyEspe", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=12.5, spaceAfter=5, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="CaptionEspe", parent=styles["BodyText"], fontName="Helvetica-Oblique", fontSize=8.5, leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#505A66"), spaceAfter=9))
styles.add(ParagraphStyle(name="CodeEspe", parent=styles["Code"], fontName="Courier", fontSize=6.8, leading=8.2, leftIndent=5, rightIndent=5, backColor=colors.HexColor("#F1F4F7"), borderColor=colors.HexColor("#D8E0E8"), borderWidth=.5, borderPadding=5, spaceBefore=2, spaceAfter=1))
story = []

def body(text): story.append(Paragraph(text, styles["BodyEspe"]))
def heading(text, level=1): story.append(Paragraph(escape(text), styles["Section" if level == 1 else "Subsection"]))
def code(text): story.append(Preformatted(text.strip("\n"), styles["CodeEspe"]))
def figure(filename, caption, width=6.15):
    img = Image(str(MEDIA / filename), width=width*inch, height=4.05*inch, kind="proportional")
    img.hAlign = "CENTER"
    story.extend([img, Paragraph(escape(caption), styles["CaptionEspe"])])

# Institutional cover based on the supplied ESPE template. The original confidential screenshot is not used.
logo = Image(str(MEDIA / "image1.png"), width=6.35*inch, height=.72*inch, kind="proportional"); logo.hAlign="CENTER"
story.extend([Spacer(1, .2*inch), logo, Spacer(1, .38*inch), Paragraph("UNIVERSIDAD DE LAS FUERZAS ARMADAS - ESPE", styles["CoverTitle"]),
              Paragraph("SEDE SANTO DOMINGO DE LOS TSÁCHILAS", styles["Heading2"]), Spacer(1,.25*inch)])
logo2=Image(str(MEDIA / "image2.png"), width=2.0*inch, height=.55*inch, kind="proportional"); logo2.hAlign="CENTER"; story.extend([logo2,Spacer(1,.35*inch)])
for row in [
    "DEPARTAMENTO: Ciencias de la Computación - DCCO-SS",
    "CARRERA: Ingeniería en Tecnologías de la Información",
    "PERIODO: Octubre 2026 – Febrero 2027",
    "ASIGNATURA: Desarrollo web para integración de tecnologías",
    "TEMA: Examen U2 – Aplicación PrimeVideo MVC",
    "INTEGRANTE: Ushiña Andrés",
    "NIVEL-PARALELO / NRC: NRC 32815",
    "DOCENTE: Ing. Geovanny Brito",
    "FECHA DE ENTREGA: 18 de noviembre de 2026",
]: story.append(Paragraph(escape(row), styles["CoverMeta"]))
story.extend([Spacer(1,.5*inch),Paragraph("SANTO DOMINGO – ECUADOR",styles["CoverTitle"]),PageBreak()])

heading("1. Objetivo")
body("Desarrollar una aplicación web MVC inspirada en Prime Video, conectada a PostgreSQL mediante Entity Framework Core, con catálogo audiovisual, consultas LINQ, autenticación y roles, TOTP y una migración Code First para favoritos.")
heading("2. Desarrollo y evidencias")
heading("2.1. Base de datos y Database First",2)
body("Se trabajó sobre primevideodb y el script PostgreSQL entregado. El esquema contiene siete tablas: content, person, genre, country, content_person, content_genre y content_country. El contexto y las entidades Database First se generaron desde el esquema real.")
code("""psql -U admin -d primevideodb -f Database/PrimeVideoDB_PostgreSQL.sql
dotnet ef dbcontext scaffold $env:PRIMEVIDEO_IDENTITY_CONNECTION Npgsql.EntityFrameworkCore.PostgreSQL
--context PrimeVideoGeneratedContext --context-dir Data/DatabaseFirst
--output-dir Models/DatabaseFirst --namespace appPrimeVideo.Models.DatabaseFirst
--context-namespace appPrimeVideo.Data.DatabaseFirst --no-onconfiguring --schema public""")
body("Contexto generado: Data/DatabaseFirst/PrimeVideoGeneratedContext.cs. Entidades: Models/DatabaseFirst. Identity utiliza el contexto separado Data/ApplicationDbContext.cs.")
figure("image3.png","Figura 1. Definición SQL de las tablas comerciales.",6.0)
figure("figure_tables.png","Figura 2. Las siete tablas comerciales en PostgreSQL.",6.15)
figure("image5.png","Figura 3. Relaciones entre contenidos, personas, países y géneros.",5.7)

heading("2.2. Catálogo de PrimeVideo",2)
body("CatalogoController consulta el contexto generado. El listado filtra por título y tipo; la vista de detalles carga géneros, países y créditos relacionados.")
code("""var query = db.Contents.AsNoTracking();
if (!string.IsNullOrWhiteSpace(q))
    query = query.Where(c => EF.Functions.ILike(c.Title, $\"%{q.Trim()}%\"));
if (!string.IsNullOrWhiteSpace(tipo))
    query = query.Where(c => c.ContentType == tipo);
return View(await query.OrderBy(c => c.Title).Take(250).ToListAsync());""")
body("Archivo: Controllers/CatalogoController.cs. Falta adjuntar una captura funcional: el rol de conexión actual no tiene permiso SELECT en las tablas públicas.")

heading("2.3. Reportes LINQ",2)
body("El reporte A agrupa por tipo de contenido y cuenta los registros. El reporte B excluye los años nulos, agrupa por año, ordena por cantidad y devuelve cinco resultados.")
code("""var distribucion = await db.Contents.AsNoTracking()
    .GroupBy(c => c.ContentType)
    .Select(g => new DistribucionTipo(g.Key, g.Count()))
    .OrderByDescending(x => x.Cantidad).ToListAsync();""")
code("""var anios = await db.Contents.AsNoTracking()
    .Where(c => c.ReleaseYear != null)
    .GroupBy(c => c.ReleaseYear!.Value)
    .Select(g => new ContenidoPorAnio(g.Key, g.Count()))
    .OrderByDescending(x => x.Cantidad).ThenByDescending(x => x.Anio)
    .Take(5).ToListAsync();""")
body("Archivo: Controllers/ReportesController.cs. Operadores: AsNoTracking, GroupBy, Select, Count, OrderByDescending, ThenByDescending y Take. Los resultados se representan en Views/Reportes/Index.cshtml. La consulta no pudo ejecutarse porque el rol de conexión no tiene SELECT en public.")

heading("2.4. ASP.NET Core Identity y roles",2)
body("Identity utiliza ApplicationDbContext y Npgsql. En el inicio se aplican migraciones y se crean los roles Administrador y Consulta. AdministracionController permite asignar un rol a cada usuario y está protegido para Administrador.")
code("""builder.Services.AddDefaultIdentity<IdentityUser>()
    .AddRoles<IdentityRole>()
    .AddEntityFrameworkStores<ApplicationDbContext>();
app.UseAuthentication();
app.UseAuthorization();
app.MapRazorPages();""")
code("""[Authorize(Roles = \"Administrador\")]
public sealed class ReportesController(PrimeVideoGeneratedContext db) : Controller""")
code("""foreach (var role in new[] { \"Administrador\", \"Consulta\" })
    if (!await roles.RoleExistsAsync(role))
        await roles.CreateAsync(new IdentityRole(role));""")
body("Las páginas estándar de registro, inicio de sesión y cuenta se sirven con la interfaz oficial integrada de Identity. El scaffolder no pudo generar copias locales dentro de Areas/Identity/Pages con el SDK .NET 11 preview instalado.")

heading("2.5. Autenticación multifactor",2)
body("La interfaz de Identity dispone de Mi cuenta > Autenticación de dos factores y soporte para aplicaciones autenticadoras TOTP. Falta validar el segundo factor en una cuenta de la base de evaluación y adjuntar esa evidencia.")

heading("2.6. Migración Code First",2)
body("La entidad Favorito se agrega al contexto ApplicationDbContext, separado de Database First. Incluye identificador, usuario, contenido y fecha de registro.")
code("""public sealed class Favorito
{
    public int Id { get; set; }
    public string UsuarioId { get; set; } = string.Empty;
    public int ContenidoId { get; set; }
    public DateTime FechaRegistro { get; set; } = DateTime.UtcNow;
}""")
code("""dotnet ef migrations add IdentityAndFavorites --context ApplicationDbContext
dotnet ef database update --context ApplicationDbContext""")
body("La migración IdentityAndFavorites se generó en Data/Migrations/Identity. PostgreSQL rechazó su aplicación porque admin no tiene CREATE en el esquema public. No se afirma que la tabla ya exista.")

heading("3. Conclusiones")
body("Se implementaron MVC en .NET 10, el contexto y entidades Database First generados desde PostgreSQL, el catálogo filtrable, reportes LINQ, Identity con roles, soporte TOTP y la entidad Favorito con su migración. El proyecto compila en configuración Release.")
body("Pendiente: conceder a admin USAGE y CREATE en public y SELECT en las siete tablas para aplicar y probar la migración. No se generaron copias locales de todas las páginas Identity; SMTP y Google no se implementaron.")

def page(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#D8E0E8")); canvas.line(.65*inch, A4[1]-.48*inch, A4[0]-.65*inch, A4[1]-.48*inch)
        canvas.setFont("Helvetica",8); canvas.setFillColor(colors.HexColor("#536273")); canvas.drawString(.65*inch,A4[1]-.38*inch,"ESPE · Examen U2 · PrimeVideo")
    canvas.setFont("Helvetica",8); canvas.setFillColor(colors.HexColor("#536273")); canvas.drawCentredString(A4[0]/2,.34*inch,f"{doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=.7*inch, leftMargin=.7*inch, topMargin=.65*inch, bottomMargin=.58*inch, title="Informe técnico PrimeVideo", author="Ushiña Andrés")
doc.build(story,onFirstPage=page,onLaterPages=page)
print(OUT)
