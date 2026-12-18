namespace appPrimeVideo.Models.Catalogo;

public sealed class ReportesViewModel
{
    public List<DistribucionTipo> Distribucion { get; init; } = [];
    public List<ContenidoPorAnio> Anios { get; init; } = [];
}
public sealed record DistribucionTipo(string Tipo, int Cantidad);
public sealed record ContenidoPorAnio(int Anio, int Cantidad);
