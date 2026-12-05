namespace Programowanie_3_studia.Projekt6_Tlumacz.Model;

/// <summary>Klient zlecający tłumaczenia. Asocjacja 1 -> 0..* z <see cref="Zlecenie"/>.</summary>
public class Klient
{
    private readonly List<Zlecenie> zlecenia = new();

    public int Id { get; }
    public string Imie { get; }
    public string Nazwisko { get; }

    public IReadOnlyList<Zlecenie> Zlecenia => zlecenia;

    public Klient(int id, string imie, string nazwisko)
    {
        Id = id;
        Imie = imie ?? throw new ArgumentNullException(nameof(imie));
        Nazwisko = nazwisko ?? throw new ArgumentNullException(nameof(nazwisko));
    }

    public void DodajZlecenie(Zlecenie zlecenie)
    {
        ArgumentNullException.ThrowIfNull(zlecenie);
        if (zlecenie.Klient != this)
            throw new InvalidOperationException("Zlecenie należy do innego klienta.");
        if (!zlecenia.Contains(zlecenie))
            zlecenia.Add(zlecenie);
    }

    public override string ToString() => $"{Imie} {Nazwisko} (#{Id})";
}
