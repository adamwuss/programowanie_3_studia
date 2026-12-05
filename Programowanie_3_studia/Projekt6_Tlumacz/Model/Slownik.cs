namespace Programowanie_3_studia.Projekt6_Tlumacz.Model;

/// <summary>
/// Słownik PL -> EN. Kompozycja: słownik jest właścicielem dokładnie 8 obiektów <see cref="Slowo"/>.
/// </summary>
public class Slownik
{
    public const int MaksLiczbaSlow = 8;

    private readonly Dictionary<string, Slowo> slowa = new(StringComparer.OrdinalIgnoreCase);

    public IReadOnlyCollection<Slowo> Slowa => slowa.Values;

    public Slownik() { }

    public void Dodaj(Slowo slowo)
    {
        ArgumentNullException.ThrowIfNull(slowo);
        if (slowa.ContainsKey(slowo.Polskie))
            throw new InvalidOperationException($"Słowo '{slowo.Polskie}' już jest w słowniku.");
        if (slowa.Count >= MaksLiczbaSlow)
            throw new InvalidOperationException($"Słownik może zawierać maksymalnie {MaksLiczbaSlow} słów.");

        slowa.Add(slowo.Polskie, slowo);
    }

    public bool Zawiera(string polskie) => slowa.ContainsKey(polskie);

    public string Tlumacz(string polskie)
    {
        if (!slowa.TryGetValue(polskie, out var slowo))
            throw new KeyNotFoundException($"Brak słowa '{polskie}' w słowniku.");
        return slowo.Angielskie;
    }
}
