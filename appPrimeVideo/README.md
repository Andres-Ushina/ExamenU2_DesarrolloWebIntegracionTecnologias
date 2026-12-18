# PrimeVideo MVC

Aplicación ASP.NET Core MVC para la evaluación. Requiere .NET 10 y PostgreSQL.

## Configuración local

Configura la variable de entorno `PRIMEVIDEO_IDENTITY_CONNECTION` o `ConnectionStrings__IdentityConnection`. No guardes contraseñas en `appsettings.json`. El valor de ejemplo `CHANGE_ME` debe sustituirse localmente.

```powershell
dotnet restore
dotnet tool restore --tool-manifest .config/dotnet-tools.json
dotnet ef migrations add IdentityAndFavorites --context ApplicationDbContext
dotnet ef database update --context ApplicationDbContext
dotnet run
```

Al iniciar, la aplicación aplica las migraciones del contexto Identity y crea los roles `Administrador` y `Consulta`. El alta de favoritos usa el contexto Identity, separado del contexto comercial Database First.

Para crear automáticamente la primera cuenta administradora, configura `Identity__AdminEmail` y `Identity__AdminPassword` en el entorno local antes del primer inicio. No incluyas esos valores en el repositorio.

La configuración de TOTP está disponible en **Mi cuenta > Autenticación de dos factores**. La interfaz de Identity permite registrar una app autenticadora mediante QR o clave manual, validar el código y usar el segundo factor al iniciar sesión.

## Database First del catálogo

Las entidades y el contexto generados desde PostgreSQL están en `Models/DatabaseFirst` y `Data/DatabaseFirst/PrimeVideoGeneratedContext.cs`. El contexto Database First se mantiene separado de `ApplicationDbContext` y sus migraciones Identity/Favoritos.

Comando Database First usado:

```powershell
dotnet ef dbcontext scaffold $env:PRIMEVIDEO_IDENTITY_CONNECTION Npgsql.EntityFrameworkCore.PostgreSQL --context PrimeVideoGeneratedContext --context-dir Data/DatabaseFirst --output-dir Models/DatabaseFirst --namespace appPrimeVideo.Models.DatabaseFirst --context-namespace appPrimeVideo.Data.DatabaseFirst --no-onconfiguring --schema public
```

Para importar el script en una base vacía: `psql -U postgres -d primevideodb -f Database/PrimeVideoDB_PostgreSQL.sql`. El script elimina las tablas comerciales existentes antes de recrearlas; úsalo únicamente en una base de evaluación que puedas reconstruir.

Si la conexión de la aplicación usa el rol `admin`, un dueño de la base debe concederle los permisos mínimos con `psql -U postgres -d primevideodb -f Database/GrantAppPermissions.sql`.
