namespace Programowanie_3_studia.Projekt6_Tlumacz.Model;

/// <summary>Tekst (oryginał albo tłumaczenie) powiązany z plikiem.</summary>
public class Tekst
{
    private static readonly char[] Separatory = [' ', '\t', '\r', '\n', '.', ',', ';', ':', '!', '?'];

    public string Tresc { get; }
    public string NazwaPliku { get; }

    /// <summary>Długość tekstu w znakach.</summary>
    public int Dlugosc { get; }

    public Tekst(string tresc, string nazwaPliku)
    {
        Tresc = tresc ?? throw new ArgumentNullException(nameof(tresc));
        NazwaPliku = nazwaPliku ?? throw new ArgumentNullException(nameof(nazwaPliku));
        Dlugosc = Tresc.Length;
    }

    public string[] PodzielNaSlowa() =>
        Tresc.Split(Separatory, StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);

    public override string ToString() => $"{NazwaPliku} ({Dlugosc} zn.)";
}
