using Programowanie_3_studia.Projekt6_Tlumacz.Model;
using Programowanie_3_studia.Projekt6_Tlumacz.Pliki;
using Programowanie_3_studia.Projekt6_Tlumacz.Zdarzenia;

namespace Programowanie_3_studia.Projekt6_Tlumacz.Uslugi;

/// <summary>
/// Klasa nadrzędna (fasada): przyjmuje zlecenia od klientów, zleca tłumaczenie,
/// subskrybuje zdarzenie <see cref="Tlumacz.NieznaneSlowo"/> i udostępnia zapytania LINQ.
/// </summary>
public class BiuroTlumaczen
{
    private readonly Tlumacz tlumacz;
    private readonly List<Klient> klienci = new();
    private readonly List<Zlecenie> zlecenia = new();
    private readonly List<string> bledy = new();

    public IReadOnlyList<Klient> Klienci => klienci;
    public IReadOnlyList<Zlecenie> Zlecenia => zlecenia;
    public IReadOnlyList<string> Bledy => bledy;

    public BiuroTlumaczen(Tlumacz tlumacz)
    {
        this.tlumacz = tlumacz ?? throw new ArgumentNullException(nameof(tlumacz));
        this.tlumacz.NieznaneSlowo += Tlumacz_NieznaneSlowo;
    }

    public void DodajKlienta(Klient klient)
    {
        ArgumentNullException.ThrowIfNull(klient);
        if (klienci.Any(k => k.Id == klient.Id))
            throw new InvalidOperationException($"Klient o Id={klient.Id} już istnieje.");
        klienci.Add(klient);
    }

    public Zlecenie PrzyjmijZlecenie(Klient klient, string sciezkaWej)
    {
        ArgumentNullException.ThrowIfNull(klient);
        if (!klienci.Contains(klient))
            throw new InvalidOperationException($"Klient {klient} nie jest zarejestrowany w biurze.");

        var tekst = MenedzerPlikow.OdczytajTekst(sciezkaWej);
        var zlecenie = new Zlecenie(zlecenia.Count + 1, klient, tekst);
        zlecenia.Add(zlecenie);
        return zlecenie;
    }

    public void WykonajZlecenie(Zlecenie zlecenie, string sciezkaWyj)
    {
        ArgumentNullException.ThrowIfNull(zlecenie);

        if (tlumacz.Przetlumacz(zlecenie))
            MenedzerPlikow.ZapiszTekst(sciezkaWyj, zlecenie.Tlumaczenie!);
    }

    private void Tlumacz_NieznaneSlowo(object? sender, NieznaneSlowoEventArgs e)
    {
        bledy.Add($"[{e.NazwaPliku}] słowo spoza słownika: '{e.Slowo}' (pozycja {e.Pozycja})");
    }

    // ---------------- zapytania LINQ ----------------

    /// <summary>Ile tekstów przetłumaczono dla każdego klienta (także 0).</summary>
    public Dictionary<Klient, int> LiczbaTekstowNaKlienta() =>
        (from k in klienci
         join z in zlecenia.Where(z => z.Status == StatusZlecenia.Przetlumaczone)
             on k equals z.Klient into przetlumaczone
         select new { Klient = k, Liczba = przetlumaczone.Count() })
        .ToDictionary(x => x.Klient, x => x.Liczba);

    /// <summary>Średnia długość (w znakach) tekstów zleconych przez każdego klienta.</summary>
    public Dictionary<Klient, double> SredniaDlugoscNaKlienta() =>
        (from z in zlecenia
         group z by z.Klient into g
         select new { Klient = g.Key, Srednia = g.Average(z => z.Oryginal.Dlugosc) })
        .ToDictionary(x => x.Klient, x => x.Srednia);

    public IEnumerable<Zlecenie> ZleceniaKlienta(Klient klient) =>
        from z in zlecenia
        where z.Klient == klient
        orderby z.DataZlecenia
        select z;

    public IEnumerable<Zlecenie> ZleceniaZBledem() =>
        zlecenia.Where(z => z.Status == StatusZlecenia.Blad);
}
